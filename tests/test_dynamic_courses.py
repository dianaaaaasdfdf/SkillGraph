"""Offline tests: no AWS calls; illustrative course and skill evidence only."""
import hashlib
import io
import json
import unittest
from unittest.mock import patch

import sources
import engine

ROOT = 'skillgraph_pilot_v4/'
CODE = 'TEST900'
REG = dict(code=CODE, course_name='Network Analysis Demonstration', filename=CODE+'.md')
BODY = (f'{CODE} Network Analysis Demonstration\nLearning outcome: students will use Python and SQL.\n' + 'This is a fictional test document for validation only. '*8).encode()
REGKEY = ROOT+'course-registry/'+CODE+'.json'
DOCKEY = ROOT+'syllabus-documents/'+CODE+'.md'
APPKEY = ROOT+'approved/'+CODE+'.json'

def encode(x):
    return json.dumps(x).encode()

class FakeS3:
    def __init__(self, objects):
        self.objects = objects.copy()
    def get_paginator(self, operation):
        assert operation == 'list_objects_v2'
        return self
    def paginate(self, Bucket, Prefix):
        return [{'Contents': [{'Key': k, 'Size': len(v)} for k,v in sorted(self.objects.items()) if k.startswith(Prefix)]}]
    def get_object(self, Bucket, Key):
        return {'Body': io.BytesIO(self.objects[Key])}

class DynamicCourseTests(unittest.TestCase):
    def run_enrich(self, objects, baseline=None):
        output, meta = {}, {}
        evidence = [] if baseline is None else list(baseline)
        with patch.object(sources, 'scan', return_value=[dict(code=c, status='page_unavailable') for c in sources.CODES]):
            sources.enrich(FakeS3(objects), 'test-bucket', ROOT, lambda k,v: output.update({k:v}), 'run/', evidence, meta)
        return output, meta, evidence

    def test_existing_registry_preserved(self):
        merged, added, errors = sources.load_course_registry(FakeS3({}), 'test-bucket', ROOT)
        self.assertEqual(merged, sources.registry())
        self.assertEqual((added, errors), ([], []))

    def test_new_course_registered_and_detected_not_approved(self):
        o,m,e = self.run_enrich({REGKEY:encode(REG), DOCKEY:BODY})
        self.assertEqual((m['dynamic_courses'], m['sources_checked'], m['private_documents'], m['approved_added']), (1, 10, 1, 0))
        row = next(x for x in o['run/sources.json'] if x['code']==CODE)
        self.assertEqual(row['sha256'], hashlib.sha256(BODY).hexdigest())
        self.assertIn('Python', {x['skill'] for x in row['hits']})
        self.assertEqual(e, [])
        self.assertEqual(o['run/course_registry.json']['dynamic_courses'], [CODE])

    def test_approval_adds_new_course_fact(self):
        approval = dict(code=CODE, sha256=hashlib.sha256(BODY).hexdigest(), skills=['Python'])
        o,m,e = self.run_enrich({REGKEY:encode(REG), DOCKEY:BODY, APPKEY:encode(approval), ROOT+'approved/duplicate.json':encode(approval)})
        self.assertEqual(m['approved_added'], 1)
        self.assertEqual(e[0]['course_name'], REG['course_name'])
        ref = [dict(preferredLabel=r['esco'],conceptUri=r['esco']) for r in engine.RULES if r['esco']]
        _, facts, _ = engine.extract([],e,ref)
        self.assertEqual([(x['course_id'],x['skill_name']) for x in facts],[(CODE,'Python')])

    def test_stale_approval_does_not_add_fact(self):
        a = dict(code=CODE,sha256='stale',skills=['Python'])
        _,m,e = self.run_enrich({REGKEY:encode(REG),DOCKEY:BODY,APPKEY:encode(a)})
        self.assertEqual(m['approved_added'],0)
        self.assertEqual(e,[])

    def test_unknown_file_not_auto_registered(self):
        _,m,e = self.run_enrich({DOCKEY:BODY})
        self.assertEqual((m['dynamic_courses'],m['private_documents']), (0,0))
        self.assertEqual(e,[])

    def test_invalid_registration_and_override_rejected(self):
        old = sources.CODES[0]
        bad = {REGKEY:encode(dict(REG,filename='../outside.pdf')),ROOT+'course-registry/'+old+'.json':encode(dict(code=old,filename=old+'.pdf',course_name='wrong title'))}
        merged,added,errors = sources.load_course_registry(FakeS3(bad),'test-bucket',ROOT)
        self.assertEqual(merged,sources.registry())
        self.assertEqual(added,[])
        self.assertEqual(len(errors),2)

    def test_missing_and_wrong_identity_document_reported(self):
        o,m,_ = self.run_enrich({REGKEY:encode(REG)})
        self.assertEqual(next(r for r in o['run/sources.json'] if r['code']==CODE)['status'],'private_document_missing')
        o,m,_ = self.run_enrich({REGKEY:encode(REG),DOCKEY:b'Different unrelated subject. '*50})
        self.assertEqual(next(r for r in o['run/sources.json'] if r['code']==CODE)['private_document_status'],'rejected')
        self.assertEqual(m['private_documents'],0)

    def test_baseline_skill_does_not_duplicate(self):
        a = dict(code=CODE,sha256=hashlib.sha256(BODY).hexdigest(),skills=['Python'])
        baseline=[dict(course_id=CODE,skill_phrase='Python',include_for_coverage=True)]
        _,m,e = self.run_enrich({REGKEY:encode(REG),DOCKEY:BODY,APPKEY:encode(a)}, baseline)
        self.assertEqual(m['approved_added'],0)
        self.assertEqual(e,baseline)

if __name__ == '__main__':
    unittest.main()
