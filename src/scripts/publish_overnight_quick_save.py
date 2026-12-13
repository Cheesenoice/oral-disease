"""Publish previously completed private research notebooks without rerunning them."""
from pathlib import Path
import json,sys
import nbformat, requests
from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
from kagglesdk.kernels.types.kernels_enums import KernelExecutionType
root=Path.cwd();out=root/'docs/reports/training/overnight_publication_receipts.json';records=json.loads(out.read_text(encoding='utf-8')) if out.exists() else []
folders=['calculus_rtdetr','calculus_yolov9c','mio_d2_mobilenetv3','gum_weak_mio','crowding_wbf','gum_weak_consensus','gum_weak_balanced','calculus_inner_ciou','calculus_wise_iou_v1']
api=KaggleApi();api.authenticate()
for folder in folders:
 stage=root/'.venv/work/kaggle'/folder;metadata=json.loads((stage/'kernel-metadata.json').read_text());metadata['is_private']=False
 if any(r['kernel']==metadata['id'] for r in records): continue
 notebook=nbformat.read(stage/metadata['code_file'],4);nbformat.validate(notebook)
 request=ApiSaveKernelRequest();request.slug=metadata['id'];request.new_title=metadata['title'];request.text=json.dumps(notebook);request.language='python';request.kernel_type='notebook';request.is_private=False;request.enable_gpu=True;request.enable_internet=True;request.machine_shape='NvidiaTeslaT4';request.dataset_data_sources=metadata['dataset_sources'];request.kernel_data_sources=metadata['kernel_sources'];request.competition_data_sources=[];request.session_timeout_seconds=7200;request.kernel_execution_type=KernelExecutionType.QUICK_SAVE
 try:
  with api.build_kaggle_client() as client: result=client.kernels.kernels_api_client.save_kernel(request)
  if result.error or result.invalidDatasetSources: raise RuntimeError(f'{result.error} {result.invalidDatasetSources}')
  records.append({'kernel':metadata['id'],'version':result.versionNumber,'url':result.url,'mode':'QUICK_SAVE','execution_requested':False});print(json.dumps(records[-1]),flush=True)
 except requests.exceptions.HTTPError as error:
  print('Publication stopped:',error.response.status_code,error.response.text[:500],flush=True);break
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(records,indent=2),encoding='utf-8')
