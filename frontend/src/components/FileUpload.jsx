import React, { useState } from "react";
import { askQuestion } from "../services/api";
import { Box, Button, TextField, Typography, CircularProgress, Paper } from "@mui/material";

const Chat = ({ workspaceId }) => {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAsk = async () => {
    if (!question) return;
    setLoading(true);
    try {
      const data = await askQuestion(workspaceId, question);
      setAnswer(data.answer);
    } catch (err) {
      console.error(err);
      setAnswer("Error getting answer");
    }
    setLoading(false);
  };

  return (
    <Box sx={{ mt: 4 }}>
      <TextField
        label="Ask a question"
        variant="outlined"
        fullWidth
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />
      <Button
        variant="contained"
        sx={{ mt: 2 }}
        onClick={handleAsk}
        disabled={loading}
      >
        {loading ? <CircularProgress size={24} /> : "Ask"}
      </Button>

      {answer && (
        <Paper elevation={3} sx={{ p: 2, mt: 3 }}>
          <Typography variant="h6">Answer:</Typography>
          <Typography>{answer}</Typography>
        </Paper>
      )}
    </Box>
  );
};

export default Chat;