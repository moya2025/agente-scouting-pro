import unittest
from local_providers import ProviderPolicy
class ProviderTest(unittest.TestCase):
    def test_denial_and_one_use(self):
        p=ProviderPolicy()
        with self.assertRaises(PermissionError):p.preview("openai","model","test",{"x":1})
        p.enable("openai")
        v=p.preview("openai","model","test",{"x":1})
        with self.assertRaises(PermissionError):p.approve(v,False)
        a=p.approve(v,True)
        with self.assertRaises(PermissionError):p.authorize_once("openai","model","test",{"x":2},a)
        a=p.approve(v,True)
        self.assertTrue(p.authorize_once("openai","model","test",{"x":1},a))
        with self.assertRaises(PermissionError):p.authorize_once("openai","model","test",{"x":1},a)
        a=p.approve(v,True);p.disable("openai")
        with self.assertRaises(PermissionError):p.authorize_once("openai","model","test",{"x":1},a)
