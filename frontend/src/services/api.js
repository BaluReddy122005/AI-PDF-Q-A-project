import axios from "axios";

const API_URL = "https://ai-pdf-q-a-project-4.onrender.com"; // Deployed backend URL

export const uploadFile = async (workspace_id, file) => {
  const formData = new FormData();
  formData.append("workspace_id", workspace_id);
  formData.append("file", file);

  const response = await axios.post(`${API_URL}/upload`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
};

export const askQuestion = async (workspace_id, question) => {
  const formData = new FormData();
  formData.append("workspace_id", workspace_id);
  formData.append("question", question);

  const response = await axios.post(`${API_URL}/chat`, formData);
  return response.data;
};