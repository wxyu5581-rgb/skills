"""Unit tests for functional behaviour; not a claim of reproducing paper accuracies."""
import sys
import tempfile
from pathlib import Path
import csv
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from noise_generation import corrupt_segment,reproducible_rng,make_raw_noise
from export_recording_splits import validate_and_export

class TestNoise(unittest.TestCase):
    def setUp(self):
        self.clean=np.sin(np.linspace(0,25*np.pi,1024)) + .2
    def test_exact_snr(self):
        for kind in ('awgn','laplace','pink','impulsive'):
            with self.subTest(noise=kind):
                noisy,snr=corrupt_segment(self.clean,kind,-8,np.random.default_rng(45))
                self.assertEqual(noisy.shape,(1024,))
                self.assertAlmostEqual(snr,-8,places=6)
                self.assertAlmostEqual(float(noisy.mean()),0,places=5)
                self.assertAlmostEqual(float(noisy.std()),1,places=5)
    def test_deterministic_per_window(self):
        for noise in ('awgn','laplace','pink','impulsive'):
            a=corrupt_segment(self.clean,noise,-6,reproducible_rng(5,'recordA__window1',noise,-6))
            b=corrupt_segment(self.clean,noise,-6,reproducible_rng(5,'recordA__window1',noise,-6))
            np.testing.assert_array_equal(a[0],b[0])
    def test_pink_psd_trend(self):
        x=make_raw_noise(65536,'pink',np.random.default_rng(99))
        f=np.fft.rfftfreq(len(x)); p=np.abs(np.fft.rfft(x))**2
        m=(f>0.01)&(f<0.2)
        slope=np.polyfit(np.log10(f[m]),np.log10(p[m]+1e-20),1)[0]
        self.assertLess(slope,-0.85)
        self.assertGreater(slope,-1.15)
    def test_invalid_split_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'original.csv'
            with p.open('w',newline='') as fh:
                w=csv.writer(fh);w.writerow(('recording_id','label','split'))
                w.writerows([('a','0','train'),('a','0','test'),('b','1','validation')])
            with self.assertRaises(ValueError):validate_and_export(p,Path(d)/'out')

if __name__=='__main__':unittest.main()