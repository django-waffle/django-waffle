from django.http import HttpResponse, StreamingHttpResponse
from django.test import RequestFactory, TestCase, override_settings

from waffle.middleware import WaffleMiddleware

class MiddlewareTests(TestCase):
    def setUp(self):
        self.request = RequestFactory().get('/foo')
        self.middleware = WaffleMiddleware(lambda request: HttpResponse())

    def test_set_cookies(self):
        self.request.waffles = {'foo': [True, False], 'bar': [False, False]}
        resp = HttpResponse()
        assert 'dwf_foo' not in resp.cookies
        assert 'dwf_bar' not in resp.cookies

        resp = self.middleware.process_response(self.request, resp)
        assert 'dwf_foo' in resp.cookies
        assert 'dwf_bar' in resp.cookies

        assert 'True' == resp.cookies['dwf_foo'].value
        assert 'False' == resp.cookies['dwf_bar'].value

    def test_rollout_cookies(self):
        self.request.waffles = {'foo': [True, True],
                                'bar': [False, True],
                                'baz': [True, False],
                                'qux': [False, False]}
        resp = HttpResponse()
        resp = self.middleware.process_response(self.request, resp)
        for k in self.request.waffles:
            cookie = f'dwf_{k}'
            assert cookie in resp.cookies
            assert str(self.request.waffles[k][0]) == resp.cookies[cookie].value
            if self.request.waffles[k][1]:
                assert bool(resp.cookies[cookie]['max-age']) == self.request.waffles[k][0]
            else:
                assert resp.cookies[cookie]['max-age']

    def test_testing_cookies(self):
        self.request.waffles = {}
        self.request.waffle_tests = {'foo': True, 'bar': False}
        resp = HttpResponse()
        resp = self.middleware.process_response(self.request, resp)
        for k in self.request.waffle_tests:
            cookie = f'dwft_{k}'
            assert str(self.request.waffle_tests[k]) == resp.cookies[cookie].value
            assert not resp.cookies[cookie]['max-age']

    def test_streaming_response(self):
        self.request.waffles = {'foo': [True, False]}
        resp = StreamingHttpResponse(['content'])
        resp = self.middleware.process_response(self.request, resp)
        assert isinstance(resp, StreamingHttpResponse)
        assert resp.cookies['dwf_foo'].value == 'True'

    def process_flag_and_testing_cookies(self):
        self.request.waffles = {'foo': [True, False]}
        self.request.waffle_tests = {'bar': True}
        return self.middleware.process_response(self.request, HttpResponse())

    def test_httponly_by_default(self):
        resp = self.process_flag_and_testing_cookies()
        assert resp.cookies['dwf_foo']['httponly'] is True
        assert resp.cookies['dwft_bar']['httponly'] is True

    @override_settings(WAFFLE_COOKIE_HTTPONLY=False)
    def test_httponly_opt_out(self):
        resp = self.process_flag_and_testing_cookies()
        assert not resp.cookies['dwf_foo']['httponly']
        assert not resp.cookies['dwft_bar']['httponly']
        assert resp.cookies['dwf_foo']['secure'] is True

    @override_settings(WAFFLE_SECURE=False)
    def test_secure_independent_of_httponly(self):
        resp = self.process_flag_and_testing_cookies()
        assert not resp.cookies['dwf_foo']['secure']
        assert resp.cookies['dwf_foo']['httponly'] is True

    def test_testing_cookie_secure_by_default(self):
        resp = self.process_flag_and_testing_cookies()
        assert resp.cookies['dwft_bar']['secure'] is True

    @override_settings(WAFFLE_SECURE=False)
    def test_testing_cookie_secure_opt_out(self):
        resp = self.process_flag_and_testing_cookies()
        assert not resp.cookies['dwft_bar']['secure']
