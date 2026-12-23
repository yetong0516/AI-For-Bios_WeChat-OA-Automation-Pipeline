import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
from test_newspic import NEWSPIC, make_draft


class EventsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.draft = Path(tmp.name)
        self.data = make_draft(self.draft)
        self.data['section'] = '线下活动'
        cover, schedule, event = self.data['cards']
        schedule['role'] = 'schedule'
        event.update(role='event', start='2026-09-12', speaker='甲老师', speaker_role='主讲人',
                     affiliation='示例单位', headline='单细胞数据中的信号', short='单细胞数据',
                     organizer='学术报告', city='甲城', venue='教学楼一层报告厅', time='09:30 开始',
                     summary='报告介绍如何分析单细胞数据。', access='入校前请查阅通知。',
                     url='https://example.org/lectures/1?a=2&b=3')
        self.data['cards'].append(dict(event, city='乙城', speaker='乙老师', start='2026-09-13',
                                       url='https://example.org/lectures/2'))

    def valid(self):
        return NEWSPIC.validate_newspic(self.draft, self.data, require_rendered=False)['passed']

    def test_event_edition(self):
        self.assertTrue(self.valid())
        page = NEWSPIC.build_html(self.draft, self.data)
        self.assertEqual(page.count('class="card '), 4)
        self.assertIn('周六', page)
        self.assertIn('周日', page)
        self.assertIn('P04', page)
        self.assertEqual(page.count('长按查看通知'), 2)
        self.assertEqual(len(NEWSPIC.preview_payload(self.data)['articles'][0]['image_info']['image_list']), 4)

    def test_five_fields_and_link(self):
        for key in ('headline','speaker','summary','start','time','city','venue','url','access','affiliation'):
            with self.subTest(field=key), patch.dict(self.data['cards'][2],{key:''}):
                self.assertFalse(self.valid())
        with patch.dict(self.data['cards'][2],{'url':'javascript:alert(1)'}):
            self.assertFalse(self.valid())

    def test_bad_dates_and_duplicate(self):
        for change in ({'start':'2026-09-01'},{'end':'2026-09-11'},{'start':'2026-09-31'},{'start':'2026-09-16'}):
            with self.subTest(change=change), patch.dict(self.data['cards'][2],change):
                self.assertFalse(self.valid())
        self.data['cards'][3] = copy.deepcopy(self.data['cards'][2])
        self.assertFalse(self.valid())

    def test_multiple_schedule_pages(self):
        self.data['cards'].extend(dict(self.data['cards'][3],city='城市'+str(i)) for i in range(7))
        self.assertFalse(self.valid())
        self.data['cards'].insert(1, copy.deepcopy(self.data['cards'][1]))
        self.assertTrue(self.valid())
        page = NEWSPIC.build_html(self.draft,self.data)
        self.assertEqual(page.count('ev-schedule">'),2)
        self.assertIn('P12',page)
        self.assertIn('P04',page)

    def test_section_cannot_replace_standard_contract(self):
        self.data['section']='前沿科创'
        self.assertFalse(self.valid())
        self.data['section']='线下活动'
        self.data['cards'].pop()
        self.assertFalse(self.valid())

    def test_roles_respected(self):
        self.data['cards'][2]['role']='evidence'
        self.assertFalse(self.valid())

    def test_quick_rows_have_their_own_notices(self):
        row = dict(self.data['cards'][2], city='丙城', slot='10:00', where='示例大学',
                   url='https://example.org/lectures/3')
        self.data['cards'][1]['listings'] = [row]
        self.data['cards'][2]['layout'] = 'forum'
        self.data['cards'][2].pop('affiliation')
        self.assertTrue(self.valid())
        page = NEWSPIC.build_html(self.draft, self.data)
        self.assertIn('丙城', page)
        self.assertIn('ev-quick', page)
        self.assertIn('ev-forum', page)
        self.assertEqual(page.count('alt="通知二维码"'), 1)
        with patch.dict(row, {'url': self.data['cards'][3]['url']}):
            self.assertFalse(self.valid())
        with patch.dict(row, {'slot': ''}):
            self.assertFalse(self.valid())
        self.data['cards'][1]['listings'] = [dict(row, city=str(i),url=row['url']+str(i)) for i in range(8)]
        self.assertFalse(self.valid())
