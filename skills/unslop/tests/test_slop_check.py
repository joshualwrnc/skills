import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import slop_check as sc  # noqa: E402


class CheckerTests(unittest.TestCase):
    def test_each_regex_positive_negative(self):
        cases = {
            'Stock well-wish': ("I hope you're doing well", 'I hope your trip went well'),
            'Stock reach-out': ('I wanted to reach out', 'I reached out to catch it'),
            'Stock check-in': ('just following up', 'I followed the path'),
            'Stock patience thanks': ('thank you for your understanding', 'thank you for the photos'),
            'Stock hesitation closer': ("please don't hesitate to reach out", 'please reach out tomorrow'),
            'Stock questions closer': ('let me know if you have any questions', 'let me know when it arrives'),
            'Stock reply closer': ('looking forward to hearing from you', 'looking forward to dinner'),
            'Stock message filler': ('at your earliest convenience', 'at your local store'),
            'Draft placeholder': ('[Your name]', '[Important note]'),
            'Chatbot offer': ('I can rewrite this for you', 'I can send it for you'),
            'Canned significance': ('a testament to teamwork', 'she read the testament'),
            'Vague authority': ('experts say it works', 'the experts signed their report'),
            'Staged contrast': ("It isn't about speed. It's about care", "It isn't about speed. We need care"),
            'Empty emphasis': ('it is important to note that it rained', 'it is important to note the time'),
            'Shallow participle': ('it opened, highlighting its importance', 'highlighting text helps me read'),
            'Copula avoidance': ('serves as a venue', 'serves dinner'),
            'Signposting and filler': ("here's the thing", 'here is the book'),
            'Generic closer': ('your future self will thank you', 'thank you for the file'),
            'Rhetorical question': ('The result? It broke.', 'What was the result?'),
            'Whether contrast': ("whether you're new or experienced", 'I wonder whether it will rain'),
        }
        self.assertEqual(set(cases), set(sc.PATTERNS))
        for name, (yes, no) in cases.items():
            with self.subTest(name=name):
                self.assertTrue(sc.COMPILED[name].search(yes))
                self.assertFalse(sc.COMPILED[name].search(no))
        for text in ['not just a plan but a promise', 'not only fast but also safe', "It's not a game, it's a job"]:
            self.assertTrue(sc.COMPILED['Staged contrast'].search(text), text)

    def test_context_patterns(self):
        cases = {
            'Forced triad': ('red, blue, and green. cats, dogs, and horses. tea, coffee, and milk.', 'red, blue, and green.'),
            'Em dash overuse': ('One — two.\nThree — four.\nFive — six.', 'one — a parenthetical — end.'),
            'Stock vocabulary': ('a vibrant and pivotal moment.', 'a pivotal moment.'),
            'Short message formatting': ('# Schedule\nFriday', 'The schedule is Friday.'),
            'Repeated courtesy': ('Thanks for this. Thank you for helping.', 'Thanks, Sam. I forgot.'),
            'Uniform rhythm': (' '.join(['I went home.'] * 8), 'I went home. Then I slept.'),
        }
        for name, (yes, no) in cases.items():
            with self.subTest(name=name):
                self.assertIn(name, [h['pattern'] for h in sc.analyze(yes)['matches']])
                self.assertNotIn(name, [h['pattern'] for h in sc.analyze(no)['matches']])
        hits = sc.analyze('One — two.\nThree — four.\nFive — six.')['matches']
        self.assertIn('allowance 2', next(h['reason'] for h in hits if h['pattern'] == 'Em dash overuse'))

    def test_regressions(self):
        non_lists = [
            'each with a grippy, powder-coated finish that resists scuffs and scratches',
            'Use a unique, strong password and save it in a password manager',
            'the middle of your home, instead of inside a cabinet or behind a TV',
            'Losing invoices, customer records, contracts, or project files',
        ]
        for sample in non_lists:
            with self.subTest(sample=sample):
                self.assertEqual(list(sc.triad_candidates(sample)), [])
        self.assertEqual(len(list(sc.triad_candidates('red, blue, and green'))), 1)
        self.assertEqual(len(list(sc.triad_candidates('fast, agile and nimble'))), 1)
        def hits(name, text):
            return [h for h in sc.analyze(text)['matches'] if h['pattern'] == name]
        self.assertFalse(hits('Em dash overuse', 'Subject: Alpha — beta — gamma\nText — or any creative work — stays.'))
        long = ' '.join(['word'] * 121)
        self.assertFalse(hits('Bold lead-in', long + '\n- **Size:** 42 inches'))
        self.assertTrue(hits('Bold lead-in', 'Hi Lee,\n\n**What changed**\nThe date.'))
        self.assertTrue(hits('Bold lead-in', 'Subject: Project\n' + long + '\n**What changed**'))
        self.assertTrue(hits('Bold lead-in', long + '\n**Timing:** Timing is Friday.'))
        self.assertFalse(hits('Stock vocabulary', 'no steady pipeline and clearer feedback'))
        self.assertFalse(hits('Signposting and filler', 'At the end of the day, the lid goes in the dishwasher.'))
        self.assertTrue(hits('Whether contrast', "Whether you're new or experienced, this helps."))
        for text in ['I wanted to let you know', 'I just wanted to', 'thanks for your patience', 'thanks so much for your help']:
            self.assertTrue(sc.analyze(text)['matches'], text)

    def test_review_examples(self):
        def has(name, text):
            return any(h['pattern'] == name for h in sc.analyze(text)['matches'])
        examples = {
            'Stock well-wish': ["Hope you’re doing well", 'Hope this finds you well'],
            'Signposting and filler': ["here’s the thing"],
            'Empty emphasis': ["It’s important to note that"],
            'Whether contrast': ["Whether you’re new or old"],
            'Staged contrast': ["It’s not a problem, it’s a pleasure", "It’s not X — it’s Y", "This isn’t X; it’s Y"],
            'Stock reach-out': ["I'm reaching out"],
            'Stock hesitation closer': ["Don't hesitate to reach out", 'Do not hesitate to reach out', 'Feel free to reach out'],
            'Stock reply closer': ['I look forward to hearing from you'],
            'Stock patience thanks': ['I appreciate your patience'],
            'Stock message filler': ['Sorry for the inconvenience', 'hop on a quick call'],
            'Canned significance': ['plays a crucial role in'],
            'Generic closer': ['Ultimately, it worked', 'In conclusion, it worked'],
            'Chatbot offer': ['As an AI language model', "Here's a draft you can use", 'Certainly! Here is your revised message', 'Would you like me to make it shorter?', 'I hope this helps'],
            'Draft placeholder': ['[Your name]', '[insert link]', '[name]', '[date]', '[company]', '[link]', '{{name}}'],
        }
        for name, texts in examples.items():
            for text in texts:
                with self.subTest(name=name, text=text):
                    self.assertTrue(has(name, text))
        for text in ['I can revise it for you by Friday', 'quick heads-up', 'more than just a job', 'fortunately', 'practically a rounding error']:
            self.assertFalse(sc.analyze(text)['matches'], text)
        for text in ["Thanks for the invite.\nThanks,\nSam", 'No thanks. Thank you though!', 'Sorry I missed it. Thanks for the invite.']:
            self.assertFalse(has('Repeated courtesy', text), text)
        self.assertTrue(has('Repeated courtesy', 'Sorry about that. I am sorry again.'))
        self.assertFalse(has('Bold lead-in', '**Friday** works best'))
        self.assertFalse(has('Bold lead-in', '**4 days of development work** to update the site'))
        self.assertTrue(has('Bold lead-in', '**What changed**'))
        self.assertFalse(has('Stock vocabulary', "Prioritize the landscape photos; they're valuable"))
        self.assertTrue(has('Stock vocabulary', 'seamless, robust solutions'))
        self.assertTrue(has('Stock vocabulary', 'delves into intricate landscapes'))
        self.assertTrue(has('Stock vocabulary', 'underscores and enhances'))
        self.assertTrue(has('Stock vocabulary', 'showcases and robust'))
        self.assertFalse(has('Em dash overuse', '\ufeffSubject: One — two — three — four\nA — note.\nB — note.'))
        self.assertTrue(has('Em dash overuse', 'A — note.\nB — note.\nC — note.'))

    def test_well_wish_opening_only(self):
        def has(text):
            return any(h['pattern'] == 'Stock well-wish' for h in sc.analyze(text)['matches'])
        wish = "I hope you're doing well."
        opening = [
            wish,
            'Hi Mia, hope you are doing well',
            'Hi Mia,\n\n' + wish,
            'Hi Mia,\n' + wish,
            'Mia,\n\n' + wish,
            'Subject: Lunch\n\nHi Mia,\n\n' + wish,
            'Subject: Lunch\n' + wish,
            '\n\nGood morning Mia!\n \n' + wish,
            'Dear Dr. Lee,\n\n' + wish,
            'Hi Mia, ' + wish,
            'Hi Mia,\r\n\r\nIt has been a while.\r\n' + wish,
        ]
        later = [
            'The draft is attached.\n\n' + wish,
            'Hi Mia, the file is attached.\n\n' + wish,
            'Hi Mia,\n\nThe draft is attached.\n\n' + wish,
            'Subject: Draft\n\nHi Mia,\n\nThe draft is attached.\n \nAlso, hope all is well.',
        ]
        for text in opening:
            with self.subTest(text=text):
                self.assertTrue(has(text))
        for text in later:
            with self.subTest(text=text):
                self.assertFalse(has(text))

    def test_reporting_and_empty(self):
        result = sc.analyze('Hello.\nJust checking in.\nSee you soon.')
        self.assertEqual(result['matches'][0]['line'], 2)
        self.assertEqual(result['word_count'], 7)
        self.assertIsNotNone(result['sentence_length_spread']['stddev'])
        self.assertIsNone(sc.analyze('')['sentence_length_spread'])

    def test_cli_and_bad_path(self):
        cmd = [sys.executable, str(Path(sc.__file__))]
        result = subprocess.run(cmd + ['-', '--json'], input='Just checking in.', text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)['total_tells'], 1)
        result = subprocess.run(cmd + ['/no/such/file'], text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        result = subprocess.run(cmd + ['-'], input='Hello there.', text=True, capture_output=True, check=True)
        self.assertTrue(result.stdout.startswith('Total tells: 0; words: 2\nTells per 1,000 words:'))
        self.assertIn('unreliable under 150 words', result.stdout)
        bom_text = '\ufeffSubject: a — b — c — d\nA — note.\nB — note.'
        stdin_result = subprocess.run(cmd + ['-', '--json'], input=bom_text, text=True, capture_output=True, check=True)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'sample.txt'
            path.write_text(bom_text, encoding='utf-8')
            file_result = subprocess.run(cmd + [str(path), '--json'], text=True, capture_output=True, check=True)
        for output in (stdin_result.stdout, file_result.stdout):
            self.assertFalse(any(x['pattern'] == 'Em dash overuse' for x in json.loads(output)['matches']))


if __name__ == '__main__':
    unittest.main()
