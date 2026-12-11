import http.client,io,json,os,unittest,urllib.error
from unittest.mock import patch
from review_lib import process

class FakeResponse(io.BytesIO):
    def __enter__(self):return self
    def __exit__(self,*a):return False

class ReviewApiRetryTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'GITHUB_REPOSITORY':'o/r','GH_TOKEN':'t'});self.env.start()
        self.wait=patch.object(process,'RETRY_SECONDS',0);self.wait.start()
    def tearDown(self):self.env.stop();self.wait.stop()

    def test_dropped_connection_is_retried(self):
        calls=[]
        def opener(req,timeout):
            calls.append(req)
            if len(calls)==1:raise http.client.RemoteDisconnected('Remote end closed connection without response')
            return FakeResponse(json.dumps({'ok':1}).encode())
        with patch('urllib.request.urlopen',opener):
            self.assertEqual({'ok':1},process.api('/issues/5','PATCH',{'state':'closed'}))
        self.assertEqual(2,len(calls))

    def test_server_error_is_retried_but_client_error_is_not(self):
        calls=[]
        def server(req,timeout):
            calls.append(1)
            if len(calls)<3:raise urllib.error.HTTPError(req.full_url,502,'bad',{},None)
            return FakeResponse(b'[]')
        with patch('urllib.request.urlopen',server):self.assertEqual([],process.api('/issues'))
        self.assertEqual(3,len(calls))
        calls.clear()
        def client(req,timeout):
            calls.append(1);raise urllib.error.HTTPError(req.full_url,422,'exists',{},None)
        with patch('urllib.request.urlopen',client),self.assertRaises(urllib.error.HTTPError):process.api('/labels','POST',{})
        self.assertEqual(1,len(calls))

    def test_gives_up_after_four_tries(self):
        calls=[]
        def down(req,timeout):
            calls.append(1);raise urllib.error.URLError('down')
        with patch('urllib.request.urlopen',down),self.assertRaises(urllib.error.URLError):process.api('/issues')
        self.assertEqual(4,len(calls))

if __name__=='__main__':unittest.main()
