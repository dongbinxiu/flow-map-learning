"""Small offline tests using invented input, never actual submissions."""
import unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch
import prepare

class TestEditorial(unittest.TestCase):
    def render(self,**changes):
        data={'approved_by':'Dongbin Xiu','approved_on':'2020-01-01','title':'A & B','description':'One < two.','url':'https://example.org/p'}
        with tempfile.TemporaryDirectory() as new:
            folder=Path(new)
            (folder/'related.json').write_text(json.dumps([{**data,**changes}]),encoding='utf8')
            with patch.object(prepare,'DATA',folder):
                return prepare.related()
    def test_listing(self):
        s=self.render()
        self.assertEqual(s.count('<a '),1)
        self.assertIn('One &lt; two.',s)
        self.assertNotIn('approved_by',s)
    def test_refuse_ineligible_entries(self):
        for bad in [{'approved_by':''},{'approved_by':'Someone else'},{'approved_on':'2099-01-01'},
                    {'email':'no@address.invalid'},{'notes':'private'},{'url':'file:///secret'},{'description':''}]:
            with self.subTest(change=bad), self.assertRaises(ValueError):
                self.render(**bad)
    def test_intake(self):
        def render(form='',email=''):return prepare.intake({'submission_form':form,'submission_email':email})
        self.assertIn('closed',render())
        self.assertIn('Prepare email',render(email='editor@example.org'))
        self.assertIn('Open submission form',render('https://forms.gle/example'))
        for invalid in ['https://docs.google.com/forms/d/example/edit','https://docs.google.com/spreadsheets/d/example/edit','http://forms.gle/123']:
            with self.assertRaises(ValueError):render(invalid)
if __name__=='__main__':unittest.main()
