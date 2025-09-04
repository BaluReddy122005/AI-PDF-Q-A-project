import axios from "axios";

const API_URL = "http://127.0.0.1:8000"; // Backend URL

export const uploadFile = async (workspace_id, file) => {
  const formData = new FormData();
  formData.append("workspace_id", workspace_id);
  formData.append("file", file);

  const response = await axios.post(`${API_URL}/upload`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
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