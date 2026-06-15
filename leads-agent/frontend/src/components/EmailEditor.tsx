/** Email editor component — view and edit cold email drafts. */

import React, { useState, useEffect } from 'react';
import {
  Paper,
  TextField,
  Typography,
  Box,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Snackbar,
  Alert,
} from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import type { EmailDraft } from '../types';
import { TONE_OPTIONS } from '../utils/constants';

interface EmailEditorProps {
  draft: EmailDraft | null;
  onSave: (draftId: number, data: Partial<EmailDraft>) => Promise<void>;
  readOnly?: boolean;
}

const EmailEditor: React.FC<EmailEditorProps> = ({ draft, onSave, readOnly = false }) => {
  const [subject, setSubject] = useState('');
  const [body, setBody] = useState('');
  const [tone, setTone] = useState('professional');
  const [snackOpen, setSnackOpen] = useState(false);
  const [snackMsg, setSnackMsg] = useState('');

  useEffect(() => {
    if (draft) {
      setSubject(draft.subject || '');
      setBody(draft.body || '');
      setTone(draft.tone || 'professional');
    }
  }, [draft]);

  const handleSave = async () => {
    if (!draft) return;
    try {
      await onSave(draft.id, { subject, body, tone });
      setSnackMsg('保存成功');
      setSnackOpen(true);
    } catch {
      setSnackMsg('保存失败');
      setSnackOpen(true);
    }
  };

  const handleCopy = () => {
    const text = `Subject: ${subject}\n\n${body}`;
    navigator.clipboard.writeText(text).then(() => {
      setSnackMsg('已复制到剪贴板');
      setSnackOpen(true);
    });
  };

  if (!draft) {
    return (
      <Paper sx={{ p: 3, textAlign: 'center' }}>
        <Typography color="text.secondary">暂无开发信内容</Typography>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
          开发信编辑器
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            size="small"
            startIcon={<ContentCopyIcon />}
            onClick={handleCopy}
          >
            复制
          </Button>
          {!readOnly && (
            <Button
              size="small"
              variant="contained"
              startIcon={<SaveIcon />}
              onClick={handleSave}
            >
              保存
            </Button>
          )}
        </Box>
      </Box>

      <Box sx={{ mb: 2 }}>
        <FormControl size="small" sx={{ minWidth: 120 }}>
          <InputLabel>语气风格</InputLabel>
          <Select
            value={tone}
            label="语气风格"
            onChange={(e) => setTone(e.target.value)}
            disabled={readOnly}
          >
            {TONE_OPTIONS.map((opt) => (
              <MenuItem key={opt.value} value={opt.value}>
                {opt.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>

      <TextField
        fullWidth
        label="邮件主题"
        value={subject}
        onChange={(e) => setSubject(e.target.value)}
        disabled={readOnly}
        size="small"
        sx={{ mb: 2 }}
      />

      <TextField
        fullWidth
        label="邮件正文"
        value={body}
        onChange={(e) => setBody(e.target.value)}
        disabled={readOnly}
        multiline
        rows={12}
        sx={{ '& .MuiOutlinedInput-root': { fontFamily: 'monospace' } }}
      />

      <Snackbar
        open={snackOpen}
        autoHideDuration={2000}
        onClose={() => setSnackOpen(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={() => setSnackOpen(false)} severity="success" sx={{ width: '100%' }}>
          {snackMsg}
        </Alert>
      </Snackbar>
    </Paper>
  );
};

export default EmailEditor;
