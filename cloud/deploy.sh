gcloud run deploy ai-file-qa-chatbot \
  --image gcr.io/$PROJECT_ID/ai-file-qa-chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated