import json
import unittest
from translation_self_review import DIMENSIONS,EditorialReviewError,iteratively_self_review
def review(candidate,score=4,issues=None,critical=None,corrected=None):
 clean=score>=4 and not (issues or []) and not (critical or [])
 return json.dumps({"scores":{k:score for k in DIMENSIONS},"critical_errors":critical or [],"issues":issues or [],"corrected_output":corrected if corrected is not None else (None if clean else candidate)})
class EditorialSelfReviewTests(unittest.TestCase):
 def setUp(self):
  self.source='MATERIALE SORGENTE JSON: {"pages":[{"paragraphs":["Source"]}]}'
  self.draft='{"pages":[{"paragraphs":["Draft"]}]}'
  self.fixed='{"pages":[{"paragraphs":["Corrected"]}]}'
 def test_passing_review_uses_null_correction_instead_of_echoing_candidate(self):
  response=review(self.draft)
  self.assertIsNone(json.loads(response)["corrected_output"])
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:response),self.draft)
 def test_bilingual_and_monolingual_passes_are_separate(self):
  calls=[]
  def model(prompt): calls.append(prompt); return review(self.draft)
  self.assertEqual(iteratively_self_review(self.source,self.draft,model),self.draft)
  self.assertEqual(len(calls),2)
  self.assertIn("REVISIONE BILINGUE",calls[0]); self.assertIn(self.source,calls[0])
  self.assertIn("REVISIONE MONOLINGUE ITALIANA",calls[1]); self.assertNotIn(self.source,calls[1])
 def test_bilingual_fail_correct_then_both_pass(self):
  responses=[review(self.draft,3,["Imprecision"],corrected=self.fixed),review(self.fixed),review(self.fixed)]
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0)),self.fixed)
  self.assertEqual(responses,[])
 def test_monolingual_correction_restarts_bilingual_validation(self):
  responses=[review(self.draft),review(self.draft,3,["Italiano innaturale"],corrected=self.fixed),
             review(self.fixed),review(self.fixed)]
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0)),self.fixed)
  self.assertEqual(responses,[])
 def test_correction_cycle_blocks_without_attempt_limit(self):
  responses=[review(self.draft),review(self.draft,3,["Italiano"],corrected=self.fixed),
             review(self.fixed,3,["Fedelta"],corrected=self.draft)]
  with self.assertRaisesRegex(EditorialReviewError,"correction cycle detected"):
   iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0))
 def test_failed_review_requests_an_explicit_correction_then_rechecks_both_passes(self):
  responses=[review(self.draft,2,["Omission"]),review(self.draft,2,["Omission"],corrected=self.fixed),
             review(self.fixed),review(self.fixed)]
  prompts=[]
  def model(prompt): prompts.append(prompt); return responses.pop(0)
  self.assertEqual(iteratively_self_review(self.source,self.draft,model),self.fixed)
  self.assertEqual(responses,[])
  self.assertIn("CORREZIONE OBBLIGATORIA",prompts[1])
  self.assertIn("Omission",prompts[1])
  self.assertIn(self.source,prompts[1])
 def test_structured_issue_objects_are_normalised_and_corrected(self):
  first={ "scores":{k:3 for k in DIMENSIONS},"critical_errors":[],
          "issues":[{"kind":"omission","detail":"missing detail"}],"corrected_output":None}
  responses=[json.dumps(first),review(self.draft,3,["Omission"],corrected=self.fixed),
             review(self.fixed),review(self.fixed)]
  prompts=[]
  def model(prompt): prompts.append(prompt); return responses.pop(0)
  self.assertEqual(iteratively_self_review(self.source,self.draft,model),self.fixed)
  self.assertIn("missing detail",prompts[1])
  self.assertEqual(responses,[])
 def test_repeated_failure_without_progress_blocks_after_correction_request(self):
  response=review(self.draft,2,["Omission"])
  with self.assertRaisesRegex(EditorialReviewError,"failed after an explicit correction request"):
   iteratively_self_review(self.source,self.draft,lambda p:response)
 def test_incomplete_score_dimensions_stop_without_an_extra_provider_call(self):
  malformed=json.loads(review(self.draft))
  malformed["scores"].pop(next(iter(malformed["scores"])))
  calls=[]
  def model(prompt): calls.append(prompt); return json.dumps(malformed)
  with self.assertRaisesRegex(EditorialReviewError,"score dimensions are incomplete"):
   iteratively_self_review(self.source,self.draft,model)
  self.assertEqual(len(calls),1)
 def test_schema_changed_correction_stops_without_an_extra_provider_call(self):
  malformed=review(self.draft,3,["Omission"],corrected='{"pages":[]}')
  calls=[]
  def model(prompt): calls.append(prompt); return malformed
  with self.assertRaisesRegex(EditorialReviewError,"changed the structured output schema"):
   iteratively_self_review(self.source,self.draft,model)
  self.assertEqual(len(calls),1)
 def test_markdown_fenced_corrected_json_is_accepted_and_revalidated(self):
  fenced="```json\n"+self.fixed+"\n```"
  first=review(self.draft,3,["Omission"],corrected=fenced)
  responses=[first,review(self.fixed),review(self.fixed)]
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0)),self.fixed)
  self.assertEqual(responses,[])
 def test_correction_with_real_line_breaks_inside_a_block_is_accepted(self):
  draft=json.dumps({"translation":"Dick Smith\nBran Ferren"}); fixed={"translation":"Dick Smith\nBran Ferren\u00e9"}
  loose=json.dumps(fixed).replace("\\n","\n")
  with self.assertRaises(json.JSONDecodeError): json.loads(loose)
  responses=[review(draft,3,["Nome"],corrected=loose),review(draft),review(draft)]
  self.assertEqual(json.loads(iteratively_self_review(self.source,draft,lambda p:responses.pop(0))),fixed)
 def test_faults_without_a_correction_go_to_the_translator_and_are_reviewed_again(self):
  bad=review(self.draft,3,["Omission"]); responses=[bad,bad,review(self.fixed),review(self.fixed)]; asked=[]
  self.assertEqual(json.loads(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0),lambda p:asked.append(p) or self.fixed)),json.loads(self.fixed))
  self.assertEqual((responses,len(asked)),([],1)); self.assertIn("Omission",asked[0]); self.assertIn(self.source,asked[0])
 def test_direct_correction_never_lowers_the_gate(self):
  bad=review(self.draft,3,["Segreto"])
  for answer,message in ((self.draft,"bilingual: critical 0, issues 1, below 4: 8"),("no","not valid JSON"),('{"pages":[]}',"changed the structured")):
   with self.assertRaisesRegex(EditorialReviewError,message) as caught: iteratively_self_review(self.source,self.draft,lambda p:bad,lambda p:answer)
   self.assertNotIn("Segreto",str(caught.exception))
 def test_monolingual_correction_does_not_receive_the_source(self):
  bad=review(self.draft,3,["Italiano"]); responses=[review(self.draft),bad,bad,review(self.fixed),review(self.fixed)]; asked=[]
  iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0),lambda p:asked.append(p) or self.fixed); self.assertNotIn(self.source,asked[0])
 def test_same_content_with_another_layout_is_not_a_correction(self):
  responses=[review(self.draft,corrected=json.dumps(json.loads(self.draft),indent=1)),review(self.draft)]
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0)),self.draft)
 def test_invalid_json_correction_stops_without_an_extra_provider_call(self):
  malformed=review(self.draft,3,["Omission"],corrected="not valid JSON")
  calls=[]
  def model(prompt): calls.append(prompt); return malformed
  with self.assertRaisesRegex(EditorialReviewError,"Editorial correction is not valid JSON"):
   iteratively_self_review(self.source,self.draft,model)
  self.assertEqual(len(calls),1)
 def test_malformed_review_json_blocks_without_retry(self):
  calls=[]
  with self.assertRaisesRegex(EditorialReviewError,"malformed JSON"):
   iteratively_self_review(self.source,self.draft,lambda p:calls.append(p) or "not json")
  self.assertEqual(len(calls),1)
 def test_markdown_fenced_json_review_is_accepted(self):
  response="```json\n"+review(self.draft)+"\n```"
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:response),self.draft)
 def test_invalid_score_blocks(self):
  data=json.loads(review(self.draft)); data["scores"][DIMENSIONS[0]]=6
  with self.assertRaisesRegex(EditorialReviewError,"integers from 1 to 5"): iteratively_self_review(self.source,self.draft,lambda p:json.dumps(data))
 def test_critical_error_blocks_after_correction_request(self):
  response=review(self.draft,critical=["Number changed"])
  with self.assertRaisesRegex(EditorialReviewError,"failed after an explicit correction request"):
   iteratively_self_review(self.source,self.draft,lambda p:response)
 def test_schema_change_blocks(self):
  with self.assertRaisesRegex(EditorialReviewError,"changed the structured output schema"):
   iteratively_self_review(self.source,self.draft,lambda p:review(self.draft,corrected='{"pages":[]}'))
 def resumed(self,first,second,corrector=None):
  """Two runs: the first stops, the second receives what was saved."""
  saved=[]
  def play(answers,log):
   def call(prompt):
    log.append(prompt); answer=answers.pop(0)
    if answer is None: raise RuntimeError("quota")
    return answer
   return call
  one,two=[],[]
  with self.assertRaises(RuntimeError) as caught: iteratively_self_review(self.source,self.draft,play(first,one),corrector,None,saved.append)
  state=json.loads(json.dumps(saved[-1])) if saved else None
  return iteratively_self_review(self.source,self.draft,play(second,two),corrector,state,saved.append),one,two,str(caught.exception)
 def test_review_continues_after_the_pass_already_superated(self):
  result,one,two,_=self.resumed([review(self.draft),None],[review(self.draft)])
  self.assertEqual(result,self.draft); self.assertEqual(len(two),1); self.assertIn("REVISIONE MONOLINGUE",two[0])
 def test_a_corrected_text_is_not_lost_and_repeats_both_passes(self):
  result,one,two,_=self.resumed([review(self.draft,3,["Omission"],corrected=self.fixed),None],[review(self.fixed),review(self.fixed)])
  self.assertEqual(result,self.fixed); self.assertIn("REVISIONE BILINGUE",two[0]); self.assertIn(self.fixed,two[0]); self.assertIn("REVISIONE MONOLINGUE",two[1])
 def test_after_an_unusable_correction_the_next_run_corrects_without_evaluating_again(self):
  for bad in ('{"pages":[]}',"not json"):
   asked=[]
   result,one,two,error=self.resumed([review(self.draft,3,["Omission"],corrected=bad)],[review(self.fixed),review(self.fixed)],lambda p:asked.append(p) or self.fixed)
   self.assertEqual(json.loads(result),json.loads(self.fixed)); self.assertEqual((len(one),len(asked),len(two)),(1,1,2)); self.assertIn("Omission",asked[0]); self.assertNotIn("Omission",error)
 def test_a_single_page_without_its_list_is_the_same_structure(self):
  draft=json.dumps([{"page":"13","translation":"Bozza","captions":["a"]}]); fixed=[{"page":"13","translation":"Corretto","captions":["b"]}]
  for wrapped in (fixed[0],{"pages":fixed},[fixed],{"translation":"Corretto","captions":["b"]}):
   responses=[review(draft,3,["Difetto"],corrected=json.dumps(wrapped)),review(draft),review(draft)]
   self.assertEqual(json.loads(iteratively_self_review(self.source,draft,lambda p:responses.pop(0))),fixed); self.assertEqual(responses,[])
  for bad,where in (([{"page":"13","translation":"Segreto","captions":["a","b"]}],".captions: 1 -> 2 elements"),([{"page":"13","Segreto":"x","captions":["a"]}],"missing translation, extra 1"),(fixed*2,"root: 1 -> 2 elements"),({"translation":"Segreto","nota":"Segreto"},"page: missing captions,page, extra 1"),({"captions":["a","b"]},"page: missing page,translation, extra 0")):
   with self.assertRaises(EditorialReviewError) as caught: iteratively_self_review(self.source,draft,lambda p:review(draft,3,["Difetto"],corrected=json.dumps(bad)))
   self.assertIn(where,str(caught.exception)); self.assertNotIn("Segreto",str(caught.exception))
 def test_a_saved_state_of_another_text_is_ignored(self):
  calls=[]; state={"review_id":"x","candidate":self.fixed,"bilingual_passed":True}
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:calls.append(p) or review(self.draft),None,state),self.draft); self.assertEqual(len(calls),2)
 def test_provider_quota_error_propagates(self):
  calls=[]
  def provider(prompt): calls.append(1); raise RuntimeError("Workers AI quota reached")
  with self.assertRaisesRegex(RuntimeError,"quota"): iteratively_self_review(self.source,self.draft,provider)
  self.assertEqual(len(calls),1)
 def test_initial_malformed_output_blocks(self):
  with self.assertRaisesRegex(EditorialReviewError,"Initial translation response"): iteratively_self_review(self.source,"bad",lambda p:self.fail("must not call"))
if __name__=="__main__": unittest.main()
