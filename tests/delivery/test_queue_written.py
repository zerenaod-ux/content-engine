"""2026-12-27: films written by the How It Ticks writer enter the render queue once, only after their look check passed."""
import datetime, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'publish'))
import ht3d_queue_written as Q


class QueueWritten(unittest.TestCase):
    def test_only_passed_films_once(self):
        q = {'films': [{'topic': 'doorbell'}]}
        w = {'films': [{'topic': 'stapler', 'state': 'look_passed', 'title': 'Why a Stapler Bends Staples', 'look_run': 7, 'at': '2026-12-27T00:00:00Z'},
                       {'topic': 'zipper', 'state': 'look_started', 'title': 'x'}, {'topic': 'padlock', 'state': 'look_refused', 'title': 'x'},
                       {'topic': 'doorbell', 'state': 'look_passed', 'title': 'x'}, {'topic': '../bad', 'state': 'look_passed', 'title': 'x'}]}
        now = datetime.datetime(2026, 12, 27, 23, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(Q.add(q, w, now), ['stapler'])
        row = q['films'][-1]
        self.assertEqual((row['tag'], row['topic_key']), ('ce-20261227-2330-stapler', 'stapler-3d'))
        self.assertEqual(Q.add(q, w, now), [])


if __name__ == '__main__':
    unittest.main()
