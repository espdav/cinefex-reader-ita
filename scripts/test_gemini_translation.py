import json,urllib.error,unittest
from unittest.mock import patch
import gemini_translation as g
from gemini_translation import GeminiInvocationError,run_gemini_prompt,probe_gemini
class Response:
 def __init__(self,data): self.data=data
 def __enter__(self): return self
 def __exit__(self,*args): return False
 def read(self): return self.data
def resp(text,status="completed"):
 return Response(json.dumps({"status":status,"steps":[{"type":"model_output","content":[{"type":"text","text":text}]}]}).encode())
class GeminiTests(unittest.TestCase):
 env={"GEMINI_API_KEY":"fake"}
 def setUp(self): g._reset_rate_state_for_tests()
 def test_missing_secret(self):
  with patch("gemini_translation.urllib.request.urlopen") as op:
   with self.assertRaisesRegex(GeminiInvocationError,"unavailable"): run_gemini_prompt("x",environ={})
   op.assert_not_called()
 def test_interactions_request_schema_and_auth(self):
  seen={}
  def op(req,timeout):
   seen["url"]=req.full_url;seen["key"]=req.get_header("X-goog-api-key");seen["body"]=json.loads(req.data);return resp('{"ok":true}')
  self.assertEqual(run_gemini_prompt("hello",environ=self.env,opener=op,clock=lambda:1),'{"ok":true}')
  self.assertEqual(seen["url"],g.ENDPOINT);self.assertEqual(seen["key"],"fake")
  self.assertEqual(seen["body"]["model"],"gemini-3.5-flash-lite")
  self.assertIs(seen["body"]["store"],False)
  self.assertEqual(seen["body"]["generation_config"]["thinking_level"],"minimal")
  self.assertEqual(seen["body"]["generation_config"]["max_output_tokens"],8192)
  self.assertEqual(seen["body"]["response_format"][0]["mime_type"],"application/json")
  self.assertNotIn("schema",seen["body"]["response_format"][0])
 def test_reviewer_response_schema_is_sent_to_interactions_api(self):
  seen={}
  schema={"type":"object","properties":{"ok":{"type":"boolean"}},"required":["ok"]}
  def op(req,timeout):
   seen["body"]=json.loads(req.data);return resp('{"ok":true}')
  self.assertEqual(run_gemini_prompt("review",environ=self.env,opener=op,clock=lambda:1,response_schema=schema),'{"ok":true}')
  self.assertEqual(seen["body"]["response_format"][0]["schema"],schema)
 def test_429_no_retry(self):
  calls=[]
  def op(req,timeout): calls.append(1);raise urllib.error.HTTPError(req.full_url,429,"limited",{},None)
  with self.assertRaisesRegex(GeminiInvocationError,"no retry"): run_gemini_prompt("x",environ=self.env,opener=op,clock=lambda:1)
  self.assertEqual(len(calls),1)
 def test_503_switches_to_chat_completions_transport(self):
  calls=[];now=[1.0]
  def sleep(seconds): now[0]+=seconds
  def op(req,timeout):
   calls.append((req.full_url,req.headers))
   if len(calls)==1: raise urllib.error.HTTPError(req.full_url,503,"busy",{},None)
   return Response(json.dumps({"choices":[{"message":{"content":json.dumps({"ok":True})}}]}).encode())
  self.assertEqual(json.loads(run_gemini_prompt("return JSON",environ=self.env,opener=op,clock=lambda:now[0],sleep_fn=sleep)),{"ok":True})
  self.assertEqual(len(calls),2)
  self.assertEqual(calls[0][0],g.ENDPOINT)
  self.assertTrue(calls[1][0].endswith("/v1beta/openai/chat/completions"))
  self.assertEqual(calls[1][1].get("Authorization"),"Bearer fake")
 def test_503_bounded_recovery_exhausts_without_write(self):
  calls=[];now=[1.0]
  def sleep(seconds): now[0]+=seconds
  def op(req,timeout):
   calls.append(req.full_url)
   raise urllib.error.HTTPError(req.full_url,503,"busy",{},None)
  with self.assertRaisesRegex(GeminiInvocationError,"recovery exhausted"):
   run_gemini_prompt("x",environ=self.env,opener=op,clock=lambda:now[0],sleep_fn=sleep)
  self.assertEqual(len(calls),4)
  self.assertEqual(g._REQUEST_COUNT,4)
 def test_403_and_incomplete_fail_closed(self):
  def op(req,timeout): raise urllib.error.HTTPError(req.full_url,403,"denied",{},None)
  with self.assertRaisesRegex(GeminiInvocationError,"Free Tier unavailable"):run_gemini_prompt("x",environ=self.env,opener=op,clock=lambda:1)
  g._reset_rate_state_for_tests()
  with self.assertRaisesRegex(GeminiInvocationError,"did not complete"):run_gemini_prompt("x",environ=self.env,opener=lambda *a,**k:resp("{}", "in_progress"),clock=lambda:1)
 def test_rate_limit_and_request_ceiling(self):
  sleeps=[];now=[1.0];clock=lambda:now[0]
  def sleep(seconds): sleeps.append(seconds);now[0]+=seconds
  op=lambda *a,**k:resp('{"ok":true}')
  run_gemini_prompt("1",environ=self.env,opener=op,clock=clock,sleep_fn=sleep)
  run_gemini_prompt("2",environ=self.env,opener=op,clock=clock,sleep_fn=sleep)
  self.assertAlmostEqual(sleeps[0],4.1);g._REQUEST_COUNT=300
  with self.assertRaisesRegex(GeminiInvocationError,"ceiling"):run_gemini_prompt("3",environ=self.env,opener=op,clock=lambda:10)
 def test_synthetic_probe_translation_and_reviewer(self):
  tr={"translation":"La miniatura è stata illuminata dal basso, non dall'alto. Il wire rig non è mai stato eliminato dal negativo originale. La performance facciale è stata animata frame per frame; non è stata usata motion capture. Il movimento di camera è durato 2,4 secondi."}
  keys=("completezza","fedelta_semantica_fattuale","italiano_naturale_corretto","tono_registro","terminologia_nomi_propri","coerenza_interna","precisione_numeri_misure_citazioni","struttura_didascalie")
  review={"scores":{k:5 for k in keys},"critical_errors":[],"issues":[],"corrected_output":None}
  values=[json.dumps(tr,ensure_ascii=False),json.dumps(review),json.dumps(review)];seen=[]
  def op(req,timeout):
   body=json.loads(req.data);seen.append(body["input"])
   if len(seen)>1: self.assertEqual(body["response_format"][0]["schema"],g.REVIEW_RESPONSE_SCHEMA)
   return resp(values.pop(0))
  probe_gemini(environ=self.env,opener=op);self.assertEqual(len(seen),3);self.assertIn("illuminated from below",seen[0])
 def test_network_error_redacted(self):
  def op(*a,**k): raise TimeoutError("sensitive-secret")
  with self.assertRaises(GeminiInvocationError) as caught:run_gemini_prompt("x",environ=self.env,opener=op,clock=lambda:1)
  self.assertNotIn("sensitive-secret",str(caught.exception))
if __name__=="__main__":unittest.main()
