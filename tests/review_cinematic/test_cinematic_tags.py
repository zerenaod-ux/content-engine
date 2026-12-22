import unittest
from review_lib.decisions import tag_from_url,video_for,file_decision
class CinematicTags(unittest.TestCase):
    def test_approved_cinematic_card_can_be_filed(self):
        tag='ce-20261117-0857-cinema-44051234755'
        url='https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@'+'a'*40+'/videos/'+tag+'.mp4'
        card={'number':42,'title':'How It Ticks: Why Direct-Drive Needs No Gearbox','body':'Watch: '+url,'html_url':'https://github.com/zerenaod-ux/content-engine/issues/42'}
        video={'tag':tag,'video':url,'title':'Why Direct-Drive Needs No Gearbox'}
        self.assertEqual(video_for(card,[video]),video)
        index,event=file_decision({'items':[]},card,video,'saved','123-1')
        self.assertEqual(index['items'][0]['folder'],'saved')
        self.assertEqual(event['tag'],tag)
    def test_mismatched_foreign_or_malformed_urls_still_fail(self):
        for url in ('https://evil.example/videos/ce-20261117-0857-cinema-44051234755.mp4','https://cdn.jsdelivr.net/gh/other/repo@gh-pages/videos/ce-20261117-0857.mp4','https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@gh-pages/videos/ce-20261117-0857-cinema-bad.mp4'):
            self.assertIsNone(tag_from_url(url))
    def test_ordinary_video_names_remain_supported(self):
        self.assertEqual(tag_from_url('https://cdn.jsdelivr.net/gh/zerenaod-ux/content-engine@gh-pages/videos/ce-20261113-2105.mp4'),'ce-20261113-2105')
    def test_legacy_component_and_long_video_names_are_supported_strictly(self):
        for tag in ('ce-20261117-0234-p4','ce-long-20261117-1921'):
            url='https://zerenaod-ux.github.io/content-engine/videos/'+tag+'.mp4'
            self.assertEqual(tag_from_url(url),tag)
        # 2026-12-21 about 10:50 PM CT: this list used to hold 'ce-20261117-0234-p0' and '-px' as tags to refuse. Since
        # 2026-12-14 a 3D film tag carries a topic word (ce-20261214-1637-toaster), and 'p0' and 'px' are valid topic
        # words under that rule, so the test had been red since then. The code was not wrong. The list now holds
        # names the rule of today still refuses; the two old names are checked as what they now are: topic tags.
        for tag in ('ce-20261117-0234-p','ce-20261117-0234-P4','ce-20261117-0234-4x','ce-20261117-0234-p4-','ce-long-bad'):
            self.assertIsNone(tag_from_url('https://zerenaod-ux.github.io/content-engine/videos/'+tag+'.mp4'),tag)
        for tag in ('ce-20261117-0234-p0','ce-20261117-0234-px'):
            self.assertEqual(tag_from_url('https://zerenaod-ux.github.io/content-engine/videos/'+tag+'.mp4'),tag)
