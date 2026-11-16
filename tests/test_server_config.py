"""サーバー起動設定の回帰テスト

Run with: python3 -m unittest discover -s tests
"""
import sys
import tempfile
import gzip
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'flask_server'))
import database


class ServerConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 他テストと同じく一時DBへ切り替える。
        # （app.py は import 時に init_db() を呼ぶため、DB_PATH を先に差し替える）
        cls.temp = tempfile.TemporaryDirectory()
        cls.original_path = database.DB_PATH
        database.DB_PATH = str(Path(cls.temp.name) / 'test_server.db')
        import app
        database.init_db()
        cls.app = app
        cls.client = app.app.test_client()

    @classmethod
    def tearDownClass(cls):
        database.DB_PATH = cls.original_path
        cls.temp.cleanup()

    def test_default_port_prefers_apache_proxy_target(self):
        """公開URLは MAMP Apache が 5002 へ ProxyPass しているため、
        既定で 5002 を最優先にしないと /QuadTecho/api/ が 503 になる。"""
        self.assertEqual(self.app.DEFAULT_PORT_ORDER[0], 5002)
        self.assertEqual(self.app.DEFAULT_PORT_ORDER, (5002, 5000, 5001, 5003))

    def test_health_endpoint_identifies_service(self):
        """フロントの接続判定は service 名で QuadTecho のAPIかを確認する。"""
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json['service'], 'QuadTecho Flask API')
        self.assertEqual(res.json['status'], 'healthy')

    def test_resolve_port_returns_int(self):
        port = self.app.resolve_port()
        self.assertIsInstance(port, int)
        self.assertGreaterEqual(port, 5000)

    # ===== 配信の最適化（gzip・キャッシュ） =====
    # 画面の JS/CSS は 1 ファイルにまとまっているため、無圧縮のままだと
    # モバイル回線で待たされやすい。転送量とキャッシュの扱いを固定する。
    def test_versioned_asset_is_gzipped_and_cached_immutably(self):
        res = self.client.get('/assets/app.js?v=202601010000',
                              headers={'Accept-Encoding': 'gzip'})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.headers.get('Content-Encoding'), 'gzip')
        self.assertIn('immutable', res.headers.get('Cache-Control', ''))
        self.assertIn('Accept-Encoding', res.headers.get('Vary', ''))
        self.assertGreater(len(gzip.decompress(res.data)), 1000)

    def test_asset_without_version_uses_short_cache(self):
        res = self.client.get('/assets/ogp.png')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.headers.get('Cache-Control'), 'public, max-age=3600')

    def test_asset_is_not_compressed_without_gzip_support(self):
        res = self.client.get('/assets/app.js?v=1')
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(res.headers.get('Content-Encoding'))

    def test_conditional_asset_request_stays_304(self):
        first = self.client.get('/assets/app.js?v=1', headers={'Accept-Encoding': 'gzip'})
        res = self.client.get('/assets/app.js?v=1', headers={
            'Accept-Encoding': 'gzip',
            'If-None-Match': first.headers['ETag'],
        })
        self.assertEqual(res.status_code, 304)
        self.assertIn('immutable', res.headers.get('Cache-Control', ''))

    def test_index_keeps_revalidating_after_build(self):
        res = self.client.get('/QuadTecho/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('no-cache', res.headers.get('Cache-Control', ''))

    # ===== 正規URLへのリダイレクト（Google に同じ画面を別URLで索引させない） =====
    def test_prefix_without_trailing_slash_redirects_to_canonical(self):
        """/QuadTecho（スラッシュなし）は /QuadTecho/ へ 301 する。"""
        res = self.client.get('/QuadTecho')
        self.assertEqual(res.status_code, 301)
        self.assertEqual(res.headers['Location'], '/QuadTecho/')

    def test_prefix_redirect_keeps_query_string(self):
        res = self.client.get('/QuadTecho?tab=board')
        self.assertEqual(res.status_code, 301)
        self.assertEqual(res.headers['Location'], '/QuadTecho/?tab=board')

    def test_public_http_request_redirects_to_https(self):
        """Cloudflare 経由の http アクセスは https の正規URLへ寄せる。"""
        res = self.client.get(
            '/QuadTecho/',
            base_url='http://plan.wawa-app.me',
            environ_overrides={'HTTP_X_FORWARDED_PROTO': 'http'},
        )
        self.assertEqual(res.status_code, 301)
        self.assertEqual(res.headers['Location'], 'https://plan.wawa-app.me/QuadTecho/')

    def test_public_https_request_serves_app(self):
        res = self.client.get(
            '/QuadTecho/',
            base_url='https://plan.wawa-app.me',
            environ_overrides={'HTTP_X_FORWARDED_PROTO': 'https'},
        )
        self.assertEqual(res.status_code, 200)

    def test_http_request_via_cloudflare_redirects_to_https(self):
        """Cloudflare Tunnel は CF-Visitor でスキームを伝える。

        Waitress は既定で X-Forwarded-* を破棄するため、CF-Visitor でも判定できる必要がある。
        """
        res = self.client.get(
            '/QuadTecho/',
            base_url='http://plan.wawa-app.me',
            environ_overrides={'HTTP_CF_VISITOR': '{"scheme":"http"}'},
        )
        self.assertEqual(res.status_code, 301)
        self.assertEqual(res.headers['Location'], 'https://plan.wawa-app.me/QuadTecho/')

    def test_https_request_via_cloudflare_serves_app(self):
        res = self.client.get(
            '/QuadTecho/',
            base_url='https://plan.wawa-app.me',
            environ_overrides={'HTTP_CF_VISITOR': '{"scheme":"https"}'},
        )
        self.assertEqual(res.status_code, 200)

    def test_other_host_is_not_redirected_to_https(self):
        """Host ヘッダ偽装で外部サイトへ飛ばされないよう、公開ホスト以外は対象外にする。"""
        res = self.client.get(
            '/QuadTecho/',
            base_url='http://example.com',
            environ_overrides={'HTTP_CF_VISITOR': '{"scheme":"http"}'},
        )
        self.assertEqual(res.status_code, 200)

    def test_local_request_without_forwarded_proto_is_not_redirected(self):
        """ローカル（127.0.0.1:5002）や Vite の proxy はそのまま動かす。"""
        res = self.client.get('/QuadTecho/')
        self.assertEqual(res.status_code, 200)

    def test_api_post_over_http_redirects_with_308_to_keep_method(self):
        """POST は 301 だと GET に変わるため、メソッドを保つ 308 を返す。"""
        res = self.client.post(
            '/QuadTecho/api/board',
            json={},
            base_url='http://plan.wawa-app.me',
            environ_overrides={'HTTP_X_FORWARDED_PROTO': 'http'},
        )
        self.assertEqual(res.status_code, 308)
        self.assertEqual(res.headers['Location'], 'https://plan.wawa-app.me/QuadTecho/api/board')

    def test_canonical_url_served_by_sitemap_document(self):
        """sitemap が案内するURL（/QuadTecho/sitemap.xml）を配信できている。"""
        res = self.client.get('/QuadTecho/sitemap.xml')
        self.assertEqual(res.status_code, 200)
        self.assertIn('https://plan.wawa-app.me/QuadTecho/', res.get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
