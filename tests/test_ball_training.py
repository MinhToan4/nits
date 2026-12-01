"""Offline training preflight and self-training selection; no models loaded."""
from pathlib import Path
import pytest
import numpy as np

from tools.colab_train_ball import class_names, settings, validate_labels, _contained
from tools.make_pseudolabels import agreed_box, box_iou


CFG=settings(Path(__file__).resolve().parents[1]/'src/rules/ball_training_thresholds.yaml')[1]


@pytest.mark.parametrize('text',[
    '0 .5 .5 .1 .1', '1 .5 .5 1 1\n0 .1 .1 .1 .1', '', '\n'])
def test_valid_and_explicit_negative_labels(text):
    assert len(validate_labels(text,2))==2


@pytest.mark.parametrize('text',[
    '0 nan .5 .1 .1','2 .5 .5 .1 .1','.5 .5 .5 .1 .1',
    '0 .5 .5 -.1 .1','0 .99 .5 .2 .2','0 .5 .5 .1',
    '0 .5 .5 .1 .1 1','not yolo', '0 .5 .5 0 .1'])
def test_corrupt_annotations_fail_early(text):
    with pytest.raises(ValueError): validate_labels(text,2)


def test_class_mapping_must_match_dataset_and_pseudo_label_ids():
    assert class_names({0:'Basketball',1:'Basketball Hoop'})==['Basketball','Basketball Hoop']
    assert len(class_names(['Basketball','Basketball Hoop','Player']))==3
    for names in [['ball','hoop'],['Basketball Hoop','Basketball'],{1:'Basketball',2:'Basketball Hoop'}]:
        with pytest.raises(ValueError): class_names(names)


def test_dataset_root_escape_rejected_without_reading_files():
    root=Path(__file__).resolve().parents[1]
    assert _contained(root,root/'data')==root/'data'
    with pytest.raises(ValueError): _contained(root,root/'..'/'secret')


def candidate(source,box=(40,40,60,60),score=.8):
    b=np.asarray(box,float)
    return dict(source=source,box=b,xy=(b[:2]+b[2:])/2,conf=score)


def test_pseudo_requires_two_detectors_and_close_supported_wrist():
    a,b=candidate('yolox'),candidate('coco',(42,40,62,60))
    assert agreed_box([a,b],[[50,60],[np.nan,np.nan]],100,CFG) is not None
    assert agreed_box([a,a],[[50,60]],100,CFG) is None
    assert agreed_box([a,b],[[500,600]],100,CFG) is None
    assert agreed_box([a,b],[[np.nan,np.nan]],100,CFG) is None
    assert agreed_box([a,b],[[50,60]],None,CFG) is None
    assert agreed_box([a,candidate('coco',score=.2)],[[50,60]],100,CFG) is None
    assert agreed_box([a,candidate('coco',(70,70,90,90))],[[50,60]],100,CFG) is None
    assert box_iou(a['box'],a['box'])==1.
