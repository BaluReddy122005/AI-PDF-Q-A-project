import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const uploadPDF = async (workspaceId, file) => {
  const formData = new FormData();
  formData.append("workspace_id", workspaceId);
  formData.append("file", file);

  const response = await axios.post(`${API_URL}/upload`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
};

export const askQuestion = async (workspaceId, question) => {
  const response = await axios.post(`${API_URL}/chat`, {
    workspace_id: workspaceId,
    question: question,
    top_k: 5, // optional (default=5 in backend)
  });
  return response.data;
};