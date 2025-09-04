// src/pages/ChatPage.jsx
import React, { useState } from "react";
import { Box, Button, TextField, Typography, Paper } from "@mui/material";
import axios from "axios";

const ChatPage = () => {
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return alert("Select a file first!");
    const formData = new FormData();
    formData.append("workspace_id", "default");
    formData.append("file", file);

    try {
      const res = await axios.post("http://127.0.0.1:8000/upload", formData);
      alert(`File uploaded: ${res.data.filename || file.name}`);
    } catch (err) {
      console.error(err);
      alert("Upload failed!");
    }
  };

  const handleAsk = async () => {
    if (!question) return alert("Enter a question!");
    const formData = new FormData();
    formData.append("workspace_id", "default");
    formData.append("question", question);

    try {
      const res = await axios.post("http://127.0.0.1:8000/chat", formData);
      setAnswer(res.data.answer);
    } catch (err) {
      console.error(err);
      alert("Question failed!");
    }
  };

  return (
    <Box
      sx={{
        maxWidth: 600,
        margin: "50px auto",
        padding: 4,
        display: "flex",
        flexDirection: "column",
        gap: 2,
        border: "1px solid #ddd",
        borderRadius: 2,
        boxShadow: 3,
      }}
    >
      <Typography variant="h4" textAlign="center">
        AI File QA Chatbot
      </Typography>

      <input type="file" onChange={handleFileChange} />
      <Button variant="contained" color="primary" onClick={handleUpload}>
        Upload File
      </Button>

      <TextField
        label="Ask a question"
        variant="outlined"
        fullWidth
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />
      <Button variant="contained" color="secondary" onClick={handleAsk}>
        Ask
      </Button>

      {answer && (
        <Paper sx={{ padding: 2, marginTop: 2, backgroundColor: "#f5f5f5" }}>
          <Typography variant="subtitle1">Answer:</Typography>
          <Typography>{answer}</Typography>
        </Paper>
      )}
    </Box>
  );
};

export default ChatPage;