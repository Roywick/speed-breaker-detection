# Research asset audit

Original transfers are preserved in /workspace/attachments. Accessible ZIP members were checked for traversal and size, extracted into separate private directories, and the serialized label cache was skipped. Duplicate training archives matched by SHA-256.

| Asset | Finding |
|---|---|
| attention.py | Original CBAM with shared bias-free channel MLP, reduction 16 and 7×7 spatial gate. SHA-256 5694b7ee0eff0d853c0942093c00d0af81594f8d5b99dc954001080457644321 |
| yolo11s_cbam_neck.yaml | One class, multiple scales, empty attention arguments. SHA-256 b3fd8a7c8584b09b9aa6e24c961cbcf8c7bddfcd7d333f9223f3ef8d2918cb72 |
| test.zip | SHA-256 72441ee250cc202199438195bb36be58a163a639d3424d318515b4769d56f600. 103 readable JPEGs and 103 matching annotation stems. 100 normalized class-zero boxes and three empty labels. Verify negatives and day/night membership against the original manifest. |
| neck_78epoch and neck_78epoch2 | Each contains training images, labels plot, arguments, a one-row results CSV and an empty weights directory. Validation split settings cannot establish test protocol. |
| E4 checkpoint | Joined part001 then part002 in binary order. 38,047,091 bytes. SHA-256 bb6895428d85a0b14c373c22d38d42e3b48f7001e3a1f58487159aade9599a51. No independent original digest supplied. |
| neck_78epoch3 and project ZIP | Exceeded the transfer limit. No longer needed for reconstruction. |
| Final PDF | Reviewed privately. Tables 4.7 and 4.8 confirm all five requested E4 percentages. The dataset section confirms the split. No report published. |

The full training datasets and other model families were excluded from deployment. No dataset, training log, checkpoint, private report or test image is bundled with the source archive. Restore only trusted copies of the two source assets before running reconstruction. Python imports execute code.
