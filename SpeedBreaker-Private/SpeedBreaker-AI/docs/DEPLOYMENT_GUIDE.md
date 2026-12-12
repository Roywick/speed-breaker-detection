# Private E4 deployment — paused

No provider resources have been created. Do not publish any model, checkpoint, dataset, report or credential. Confirm that public inference with private weights is permitted, verify account balances and obtain fresh authorization before deploying.

## Free-tier review

- https://vercel.com/legal/terms limits Hobby to personal or non-commercial use. Verify that the academic site qualifies.
- https://render.com/pricing and https://render.com/docs/free list 512 MB RAM, 750 shared hours per workspace per month and idle shutdown after 15 minutes. An attached payment method can allow charges for extra bandwidth. Use a workspace with no payment method and no billable add-ons, or stop. Free hosting has cold starts and no production guarantee.
- https://huggingface.co/docs/hub/storage-limits lists 100 GB private storage for free accounts. No account-specific quota or access has been verified.

## Staging plan after authorization

1. Confirm a private Hugging Face model repository. Only the validated e4.onnx belongs there. Verify visibility before upload. Use a fine-grained read token scoped to the single private repository. Keep the checkpoint and research assets offline.
2. Build only backend/ on Render as a free Docker web service. The Docker context excludes all model files. Set PORT=7860, HF_REPO_ID (owner/repository), HF_REVISION (full 40-character commit), HF_TOKEN (secret), CORS_ORIGINS (exact HTTPS Vercel origin). Never pass credentials as build arguments or frontend variables. Startup streams a temporary file, checks the validated SHA-256 before ONNX loading and removes it. Render startup fails closed without private configuration. GET /health must say ready=true. HTTP 200 alone is insufficient.
3. Deploy only frontend/ using Vercel Hobby, Vite, Node 24, npm ci, npm run build and dist. Set VITE_API_BASE_URL to the backend HTTPS origin. Do not import private research folders. Update allowed origins and verify cold starts, real uploads, annotated downloads, failure handling and memory under load. Never send study images to a live service without approval.
4. If costs or private use rights remain uncertain, keep E4 offline. An independently approved static research page can omit inference.

## Local evidence

The weight-free image ran without networking. A local stream substituted for Hugging Face transport, using the real verified ONNX file. Peak process RSS measured 207.5 MiB at startup, 349.6 MiB through three test images (one night detection, one daylight detection and one empty result) and 400.6 MiB after two additional 4 MP stress cases. The 4 MP and 4096 px limits reduce memory pressure. This test did not impose a Render cgroup limit or exercise provider networking, concurrent HTTP traffic or cold starts. Test again on staging before release.

## Rights


Ultralytics 8.4.14 is distributed under AGPL-3.0 with an enterprise option. Review the source-sharing and trained-model obligations with the owners before distributing or serving E4. An ONNX export alone does not settle these rights. See https://www.ultralytics.com/license. Confirm permissions for the custom module, dataset, model, report and university identity. The application does not grant a new license to any of them.

React, Vite, Tailwind, Recharts, FastAPI and ONNX Runtime use MIT terms. TypeScript and modern OpenCV use Apache-2.0. Lucide uses ISC with upstream notices. NumPy, Uvicorn and PyTorch use BSD-style terms. Pillow uses HPND. Retain applicable copyright, license and third-party notices, including those of bundled codecs and transitive packages. Complete a release-specific audit before distribution.

## Academic alternatives

The official license page includes academic use under its open-source option, with disclosure conditions. GNU AGPL section 13 addresses corresponding source for network users of modified programs. The terms alone do not resolve which model artifacts are corresponding source here. Ask the university licensing office or Ultralytics for a written answer covering this specific ONNX export, public inference and private weights. No free academic waiver was established. Changing hosts or using a private repository does not resolve licensing.

A lower-risk public option is a separately built original research summary on Vercel Hobby if eligible, with no detector, inference endpoint, bundled model, private examples, report or restricted assets. Confirm academic publication rights first. For demonstrations keep the complete app on localhost under the owner's control and use a screen share, without providing remote API access. These options have not been published.

Sources include https://www.gnu.org/licenses/agpl-3.0.en.html#section13 and https://www.ultralytics.com/license . This is a technical assessment, not a legal opinion.
