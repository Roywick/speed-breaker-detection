# E4 validation record

## Completed

- Built the supplied graph with Python 3.12, PyTorch 2.8.0+cpu, torchvision 0.23.0+cpu and Ultralytics 8.4.14. pip check found no broken requirements. The original CBAM is registered under SpeedBreakerCBAM, with 256 channels derived from layer 13. The scaled graph has one class and 502 state entries. The model constructor's shape probe confirmed strides 8, 16, 32. Concat inputs reference 6, 4, 13 and 10, preserving the pre-attention skip at 13. Detect reads 17, 20, 23.
- torch.load with weights_only=True returned an OrderedDict. All 502 entries matched strictly without renaming. Zero missing, unexpected or shape-incompatible keys.
- Nine initial pytest tests passed for readiness, metadata, invalid and oversized files, confidence bounds, three formats with unavailable weights and numerical geometry. The geometry fixture verifies RGB order, normalization, padding, one NMS pass, threshold filtering and restored coordinates. It does not test trained inference.
- TypeScript and Vite production build passed after separating the research chart into a lazy-loaded chunk. Chromium checked four routes at 390 and 1440 px, theme toggle, real local upload preview, loading, FastAPI 503 and reset. The reset assertion now waits for React to remove the image.
- Docker build passed with the host CA bundle supplied as a BuildKit secret. Container ran as UID 1000 on port 7860. GET /health returned HTTP 200 and ready=false as expected without artifacts.
- Windows PowerShell and provider deployments were not run.

## Export and parity

ONNX checker passed. Export targets CPU batch 1, RGB float32 640×640, opset 17, with raw [1,5,8400] xywh and one class score. The validation script requires all 103 JPEGs, compares PyTorch and ONNX raw outputs within 0.1 input pixel and 0.0001 score, then checks counts and ordered detections after single-pass NMS at 0.25 confidence and 0.70 IoU. The gate requires at least one detection overall, maximum 0.5 original pixel difference and 0.0001 score difference. Only a passing artifact and matching SHA-256 record can start the detector.

## Measured results

The 103-image CPU comparison passed. PyTorch and ONNX Runtime produced identical per-image counts with 100 total detections. Maximum absolute differences across post-NMS boxes were 0.00048828125 pixels and 0.00000259281 in confidence. The ONNX SHA-256 is 53033e167ebe3a85b2df301a3d1d44ebd945a04cd0b43da63527dfec4f76e155. This measures runtime agreement, not correctness against labels.

## Independent test evaluation

Ultralytics 8.4.14 DetectionValidator evaluated the restored PyTorch model on 103 images with 100 labeled instances, three backgrounds and zero corrupt images. CPU FP32, batch 8, 640 px, confidence floor 0.001, NMS IoU 0.70, maximum 300 detections, no augmentation. The report does not fully specify these settings. The interactive threshold of 0.25 is not the AP sweep. No tuning was performed.

| Metric | Report table 4.7 | Rerun | Difference in percentage points |
|---|---:|---:|---:|
| Precision | 97.93% | 96.97% | −0.96 |
| Recall | 97.00% | 97.00% | 0.00 |
| mAP@50 | 97.66% | 98.44% | +0.78 |
| mAP@50–95 | 69.56% | 69.50% | −0.06 |

Only recall reproduced exactly. These differences cannot be attributed to ONNX conversion because this evaluation used PyTorch. Verify the exact report checkpoint digest, original validation command and split manifest before claiming exact reproduction. Table 4.8 reports 96.95% daytime mAP@50 on 59 images and 99.69% nighttime on 44. No original per-image lighting assignments were found, so those two metrics have not been independently reproduced.

## Live application checks

All 10 pytest cases passed. Docker rebuilt with the validated artifact and returned ready=true on port 7860. Chromium exercised the live Vite proxy and API, preview, annotated JPEG downloads and reset at the default 0.25 setting. The following cases were selected by visual inspection and empty annotations, not by the study's lighting manifest.

| Image | Observation | Confidence |
|---|---|---|
| SB0123, night | One detection | 85.64% |
| SB0725, daylight | One detection | 86.65% |
| SB0035, empty label | No detections | — |
| SB0027, empty label | Two false positives against supplied annotations | 56.76%, 54.83% |
| SB0188, empty label | No detections | — |

Individual browser requests measured 332–616 ms of CPU session time in the first online run. These are examples under shared load. The checkpoint is a state dictionary, while the report describes best.pt. Their exact provenance cannot be verified from filenames.
