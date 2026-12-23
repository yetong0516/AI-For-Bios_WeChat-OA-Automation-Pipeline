import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from gzh_contract import FORMAT_CONTRACT, validate_image_provenance

class LocalMediaProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.source=self.root/'original.jpg'
        Image.new('RGB',(1000,700),'blue').save(self.source)
        self.fig=self.root/'images/figures/fig-1.jpg';self.fig.parent.mkdir(parents=True);self.fig.write_bytes(self.source.read_bytes())
        digest=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.item={'file':'images/figures/fig-1.jpg','source_page_url':self.source.as_uri(),'origin_url':self.source.as_uri(),'asset_type':'source_original','retrieval_method':'local-copy-original','license':'User authorized case illustration','credit':'User supplied photo','caption':'Actual case photo','sha256':digest,'width':1000,'height':700,'local_sources':[{'file':str(self.source),'sha256':digest}]}
    def checks(self):
        return validate_image_provenance(self.root,{'format_contract':FORMAT_CONTRACT,'images':[self.item]},[self.fig])[0]
    def test_attested_original_passes(self):
        self.assertTrue(all(c['ok'] for c in self.checks()))
    def test_unattested_file_uri_fails(self):
        self.item.pop('local_sources');self.assertFalse(all(c['ok'] for c in self.checks()))
    def test_changed_source_fails(self):
        Image.new('RGB',(1000,700),'red').save(self.source);self.assertFalse(all(c['ok'] for c in self.checks()))
    def test_derived_copy_cannot_claim_original(self):
        Image.new('RGB',(1000,700),'green').save(self.fig)
        self.item['sha256']=hashlib.sha256(self.fig.read_bytes()).hexdigest()
        self.assertFalse(all(c['ok'] for c in self.checks()))
    def test_video_frame_requires_timestamp(self):
        self.item.update(asset_type='source_video_frame',retrieval_method='video-frame-extract')
        provenance=next(c for c in self.checks() if c['name']=='每张图的原图/截图/自制图溯源完整')
        self.assertFalse(provenance['ok'])
