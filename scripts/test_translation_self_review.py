import json
import unittest
from translation_self_review import DIMENSIONS,EditorialReviewError,iteratively_self_review,_apply_corrections,_numbered,_numbered_text
def changes(candidate,corrected):
 """The answer of a model that wants corrected instead of candidate: only the numbered texts that differ."""
 return [{"id":number,"text":new[2]} for number,(old,new) in enumerate(zip(_numbered(json.loads(candidate)),_numbered(json.loads(corrected)),strict=True),1) if old!=new]
def review(candidate,score=4,issues=None,critical=None,corrected=None,corrections=None):
 return json.dumps({"scores":{k:score for k in DIMENSIONS},"critical_errors":critical or [],"issues":issues or [],"corrections":corrections if corrections is not None else changes(candidate,corrected) if corrected else []})
class EditorialSelfReviewTests(unittest.TestCase):
 def setUp(self):
  self.source='MATERIALE SORGENTE JSON: {"pages":[{"paragraphs":["Source"]}]}'
  self.draft='{"pages": [{"paragraphs": ["Draft"]}]}'
  self.fixed='{"pages": [{"paragraphs": ["Corrected"]}]}'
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
          "issues":[{"kind":"omission","detail":"missing detail"}],"corrections":[]}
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
 def test_the_answers_that_stopped_the_agent_can_no_longer_break_a_page(self):
  """Every kind of unusable correction seen from 26 to 28 December: the page keeps its structure and nothing stops."""
  page=[{"issue":7,"page":"13","source_heading":"H","heading":"Titolo","translation":"Primo.\n\nDick Smith\nBran Ferren","captions":["Una","","Tre"],"translation_status":"x"}]
  draft=json.dumps(page,ensure_ascii=False)
  self.assertEqual([(field,text) for _,field,text in _numbered(page)],[("heading","Titolo"),("paragraph","Primo."),("paragraph","Dick Smith\nBran Ferren"),("captions","Una"),("captions","Tre")])
  for useless in (None,"null",[],{},"testo",[None],["x"],[{"id":99,"text":"x"}],[{"id":1}],[{"text":"x"}],[{"id":1,"text":None}],[{"id":2,"text":" "}],[{"id":2,"text":"Primo."}],[{"id":0,"text":"x"}],[{"id":-1,"text":"x"}]):
   self.assertEqual(_apply_corrections(draft,useless),draft,useless)
   answer=json.dumps({"scores":{k:5 for k in DIMENSIONS},"critical_errors":[],"issues":[],"corrections":useless})
   self.assertEqual(iteratively_self_review(self.source,draft,lambda p:answer),draft)
  fixed=json.loads(_apply_corrections(draft,[{"id":"2","text":'Disse "ciao" {e} [poi]\n\nuscì.'},{"id":5,"text":"Quattro"},{"id":77,"text":"x"}]))
  self.assertEqual(fixed,[{**page[0],"translation":'Disse "ciao" {e} [poi]\nuscì.\n\nDick Smith\nBran Ferren',"captions":["Una","","Quattro"]}])
 def test_an_indexed_page_is_numbered_once_and_both_copies_are_corrected(self):
  page={"translation":"A.\n\nB.","blocks":[{"type":"h2","text":"A."},{"type":"p","text":"B."}]}; draft=json.dumps(page)
  self.assertEqual(len(_numbered(page)),2)
  self.assertEqual(json.loads(_apply_corrections(draft,[{"id":2,"text":"C."}])),{"translation":"A.\n\nC.","blocks":[{"type":"h2","text":"A."},{"type":"p","text":"C."}]})
 def test_faults_without_a_correction_go_to_the_translator_and_are_reviewed_again(self):
  bad=review(self.draft,3,["Omission"]); responses=[bad,bad,review(self.fixed),review(self.fixed)]; asked=[]
  self.assertEqual(json.loads(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0),lambda p:asked.append(p) or json.dumps({"corrections":changes(self.draft,self.fixed)}))),json.loads(self.fixed))
  self.assertEqual((responses,len(asked)),([],1)); self.assertIn("Omission",asked[0]); self.assertIn(self.source,asked[0])
 def test_direct_correction_never_lowers_the_gate(self):
  bad=review(self.draft,3,["Segreto"])
  for answer,message in (('{"corrections":[]}',"bilingual: critical 0, issues 1, below 4: 8"),("no","not valid JSON"),('{"pages":[]}',"bilingual: critical 0")):
   with self.assertRaisesRegex(EditorialReviewError,message) as caught: iteratively_self_review(self.source,self.draft,lambda p:bad,lambda p:answer)
   self.assertNotIn("Segreto",str(caught.exception))
 def test_monolingual_correction_does_not_receive_the_source(self):
  bad=review(self.draft,3,["Italiano"]); responses=[review(self.draft),bad,bad,review(self.fixed),review(self.fixed)]; asked=[]
  iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0),lambda p:asked.append(p) or json.dumps({"corrections":changes(self.draft,self.fixed)})); self.assertNotIn(self.source,asked[0])
 def test_the_same_text_is_not_a_correction(self):
  responses=[review(self.draft,corrections=[{"id":1,"text":"Draft"}]),review(self.draft)]
  self.assertEqual(iteratively_self_review(self.source,self.draft,lambda p:responses.pop(0)),self.draft)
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
  self.assertEqual(result,self.fixed); self.assertIn("REVISIONE BILINGUE",two[0]); self.assertIn(_numbered_text(self.fixed),two[0]); self.assertIn("REVISIONE MONOLINGUE",two[1])
 def test_after_an_interrupted_correction_the_next_run_corrects_without_evaluating_again(self):
  asked=[]; bad=review(self.draft,3,["Omission"]); fix=json.dumps({"corrections":changes(self.draft,self.fixed)})
  result,one,two,error=self.resumed([bad,None],[review(self.fixed),review(self.fixed)],lambda p:asked.append(p) or fix)
  self.assertEqual(json.loads(result),json.loads(self.fixed)); self.assertEqual((len(one),len(asked),len(two)),(2,1,2)); self.assertIn("Omission",asked[0]); self.assertNotIn("Omission",error)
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
