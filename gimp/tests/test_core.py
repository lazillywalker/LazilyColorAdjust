import copy
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'plug-ins/lazily-color-adjust'))
from lca_core import parse_profile, make_lut, transform_rgb, transform_rgba_u8, ProfileError


def fixture(densities=None):
    ids = ['red','green','blue','cyan','magenta','yellow','gray']
    ds = densities or [100,100,100,100,100,90,60]
    return {'app':'LazilyColorAdjust','version':'0.1.0','schemaVersion':1,
            'method':'linear-density-ratio-v1','colorSpace':'sRGB','baselineDensity':60,
            'adjustedAt':'2026-12-09T19:02:58.894Z',
            'metadata':{'printer':'','paper':'','quality':''},
            'colors':[{'id':key,'selectedDensity':d,'correctionFactor':None if d is None else 60/d}
                      for key,d in zip(ids,ds)]}


class ColorTests(unittest.TestCase):
    def test_seven_reference_targets(self):
        p = parse_profile(json.dumps(fixture()))
        lut = make_lut(p)
        corners = {'red':(1,0,0),'green':(0,1,0),'blue':(0,0,1),
                   'cyan':(0,1,1),'magenta':(1,0,1),'yellow':(1,1,0),'gray':(0,0,0)}
        for key, corner in corners.items():
            source = [1-.6*(1-v) for v in corner]
            target = [1-.6*p.factors[key]*(1-v) for v in corner]
            for actual,expected in zip(transform_rgb(*source,lut),target):
                self.assertAlmostEqual(actual,expected,places=14)

    def test_identity_and_all_six_tetrahedra(self):
        lut = make_lut(parse_profile(json.dumps(fixture([60]*7))))
        rng = random.Random(42)
        for _ in range(3000):
            rgb = tuple(rng.random() for _ in range(3))
            for actual,expected in zip(transform_rgb(*rgb,lut),rgb):
                self.assertAlmostEqual(actual,expected,places=14)

    def test_neutral_axis_unchanged(self):
        lut = make_lut(parse_profile(json.dumps(fixture())))
        for n in range(256):
            self.assertEqual(transform_rgba_u8(bytes([n,n,n,231]),lut),bytes([n,n,n,231]))

    def test_alpha_and_length_unchanged(self):
        lut = make_lut(parse_profile(json.dumps(fixture())))
        rng = random.Random(5)
        data = bytes(rng.randrange(256) for _ in range(4000))
        result = transform_rgba_u8(data,lut)
        self.assertEqual(len(data),len(result))
        self.assertEqual(data[3::4],result[3::4])
        self.assertNotEqual(data,result)
        with self.assertRaises(ValueError):
            transform_rgba_u8(b'123',lut)

    def test_extreme_factors_stay_in_gamut(self):
        lut = make_lut(parse_profile(json.dumps(fixture([20]*7))))
        for rgb in [(1,0,0),(0,0,0),(.1,.9,.3),(1,1,1)]:
            self.assertTrue(all(0<=v<=1 for v in transform_rgb(*rgb,lut)))

    def test_missing_or_invalid_profiles(self):
        for key,value in [('app','x'),('schemaVersion',True),('baselineDensity',59),
                          ('method','unknown'),('adjustedAt','2026-02-30T00:00:00Z'),
                          ('metadata',None),('colors',[])]:
            p=fixture();p[key]=value
            with self.subTest(key=key), self.assertRaises(ProfileError):
                parse_profile(json.dumps(p))
        for change in [lambda p:p['colors'][0].update(selectedDensity=None,correctionFactor=None),
                       lambda p:p['colors'][0].update(selectedDensity=True),
                       lambda p:p['colors'][0].update(selectedDensity=101),
                       lambda p:p['colors'][0].update(correctionFactor=2),
                       lambda p:p['colors'][0].update(correctionFactor=float('nan')),
                       lambda p:p['colors'][0].update(id='green')]:
            p=fixture();change(p)
            with self.assertRaises(ProfileError):
                parse_profile(json.dumps(p))
        for text in ['null','{','[]','{"x":1,"x":2}','あ'*40000]:
            with self.assertRaises(ProfileError):
                parse_profile(text)


if __name__=='__main__':
    unittest.main(verbosity=2)
