// src/components/FileUpload.jsx
import React, { useState } from "react";
import { uploadFile } from "../services/api";
import { Box, Button, Typography, CircularProgress, Paper } from "@mui/material";

const FileUpload = ({ workspaceId }) => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage("Please select a file first");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const data = await uploadFile(workspaceId, file);
      setMessage(`File uploaded successfully! Document ID: ${data.document_id}`);
      setFile(null); // reset file input
    } catch (err) {
      console.error(err);
      setMessage("Upload failed");
    }

    setLoading(false);
  };

  return (
    <Box sx={{ mt: 4 }}>
      <input
        type="file"
        accept=".pdf"
        onChange={handleFileChange}
        style={{ marginBottom: "10px" }}
      />
      <br />
      <Button
        variant="contained"
        onClick={handleUpload}
        disabled={loading}
      >
        {loading ? <CircularProgress size={24} /> : "Upload PDF"}
      </Button>

      {message && (
        <Paper elevation={3} sx={{ p: 2, mt: 3 }}>
          <Typography>{message}</Typography>
        </Paper>
      )}
    </Box>
  );
};

export default FileUpload;