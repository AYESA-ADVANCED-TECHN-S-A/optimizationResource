from collections import OrderedDict
import json
import numpy as np
from torch import Tensor


def dict_to_ordereddict(simple_dict):
	"""
	"""
	dict_list = list()
	for k, v in simple_dict.items():
		v = Tensor(np.array(v, dtype=np.float32)) if isinstance(v, list) else v
		dict_list.append((k, v))
	ordered_dict = OrderedDict(dict_list)
	return ordered_dict


def ordereddict_to_dict(ordered_dict):
	"""
	"""
	simple_dict = dict()
	for k, v in ordered_dict.items():
		v = np.array(v, dtype=np.float32).tolist() if isinstance(v, Tensor) else v
		simple_dict.update({k: v})
	return simple_dict


def save_model_to_json(model, filename='model_dict.ckpt'):
	model_od = model.state_dict()
	model_dict = ordereddict_to_dict(model_od)
	with open(filename, 'w') as f:
		json.dump(model_dict, f)


def load_model_to_json(empty_model, filename='model_dict.ckpt'):
	with open(filename, 'r') as f:
		model_dict = json.load(f)
	model_od = dict_to_ordereddict(model_dict)
	empty_model.load_state_dict(model_od)
	empty_model.eval()
	return empty_model
