/** Email Draft page — generate, view, and edit cold email drafts. */

import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import {
  Box,
  Typography,
  Grid,
  Paper,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  CircularProgress,
  Alert,
  List,
  ListItemText,
  ListItemButton,
  Divider,
} from '@mui/material';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import EmailEditor from '../components/EmailEditor';
import { getLead } from '../api/leads';
import { generateEmail, getEmailDrafts, updateEmailDraft } from '../api/emailDrafts';
import { getProductProfiles } from '../api/settings';
import type { Lead, EmailDraft, ProductProfile } from '../types';
import { TONE_OPTIONS } from '../utils/constants';

/** AI 引擎选项 */
const ENGINE_OPTIONS = [
  { value: 'openai', label: 'OpenAI GPT-4o' },
  { value: 'gemini', label: 'Gemini 2.5 Flash' },
] as const;

const EmailDraftPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const leadId = parseInt(id || '0', 10);

  const [lead, setLead] = useState<Lead | null>(null);
  const [drafts, setDrafts] = useState<EmailDraft[]>([]);
  const [selectedDraft, setSelectedDraft] = useState<EmailDraft | null>(null);
  const [profiles, setProfiles] = useState<ProductProfile[]>([]);
  const [selectedProfileId, setSelectedProfileId] = useState<number | ''>('');
  const [tone, setTone] = useState('professional');
  const [engine, setEngine] = useState('openai');
  const [customInstructions, setCustomInstructions] = useState('');
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, [leadId]);

  const loadData = async () => {
    setLoading(true);
    try {
      const leadRes = await getLead(leadId);
      if (leadRes.code === 0 && leadRes.data) {
        setLead(leadRes.data as any);
      }

      const draftsRes = await getEmailDrafts(leadId);
      if (draftsRes.code === 0 && draftsRes.data) {
        const draftList = (draftsRes.data as any) || [];
        setDrafts(draftList);
        if (draftList.length > 0) {
          setSelectedDraft(draftList[0]);
        }
      }

      const profilesRes = await getProductProfiles();
      if (profilesRes.code === 0 && profilesRes.data) {
        const profileList = (profilesRes.data as any) || [];
        setProfiles(profileList);
        const defaultProfile = profileList.find((p: ProductProfile) => p.is_default);
        if (defaultProfile) {
          setSelectedProfileId(defaultProfile.id);
        }
      }
    } catch (err: any) {
      setError(err.message || '加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);
    try {
      const res = await generateEmail(leadId, {
        product_profile_id: selectedProfileId || undefined,
        tone,
        custom_instructions: customInstructions || undefined,
        engine,
      });
      if (res.code === 0 && res.data) {
        const newDraft = res.data as any;
        setDrafts([newDraft, ...drafts]);
        setSelectedDraft(newDraft);
      } else {
        setError(res.message || '生成失败');
      }
    } catch (err: any) {
      setError(err.message || '生成失败');
    } finally {
      setGenerating(false);
    }
  };

  const handleSave = async (draftId: number, data: Partial<EmailDraft>) => {
    await updateEmailDraft(draftId, data);
    setDrafts(drafts.map((d) => (d.id === draftId ? { ...d, ...data } : d)));
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 'bold' }}>
        开发信生成 — {lead?.company_name || '加载中...'}
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Left panel: parameters */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, mb: 2 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>
              生成参数
            </Typography>

            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <FormControl size="small" fullWidth>
                <InputLabel>AI 引擎</InputLabel>
                <Select value={engine} label="AI 引擎" onChange={(e) => setEngine(e.target.value)}>
                  {ENGINE_OPTIONS.map((opt) => (
                    <MenuItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl size="small" fullWidth>
                <InputLabel>产品信息</InputLabel>
                <Select
                  value={selectedProfileId}
                  label="产品信息"
                  onChange={(e) => setSelectedProfileId(e.target.value as number)}
                >
                  <MenuItem value="">默认</MenuItem>
                  {profiles.map((p) => (
                    <MenuItem key={p.id} value={p.id}>
                      {p.company_name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl size="small" fullWidth>
                <InputLabel>语气风格</InputLabel>
                <Select value={tone} label="语气风格" onChange={(e) => setTone(e.target.value)}>
                  {TONE_OPTIONS.map((opt) => (
                    <MenuItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <TextField
                label="自定义指令"
                value={customInstructions}
                onChange={(e) => setCustomInstructions(e.target.value)}
                multiline
                rows={3}
                size="small"
                placeholder="例如：强调价格优势，突出交期快..."
              />

              <Button
                variant="contained"
                startIcon={generating ? <CircularProgress size={20} color="inherit" /> : <AutoAwesomeIcon />}
                onClick={handleGenerate}
                disabled={generating}
                fullWidth
              >
                {generating ? '生成中...' : '生成开发信'}
              </Button>
            </Box>
          </Paper>

          {/* Drafts history */}
          {drafts.length > 0 && (
            <Paper sx={{ p: 2 }}>
              <Typography variant="subtitle2" sx={{ mb: 1 }}>
                历史开发信
              </Typography>
              <List dense>
                {drafts.map((d) => (
                  <React.Fragment key={d.id}>
                    <ListItemButton
                      selected={selectedDraft?.id === d.id}
                      onClick={() => setSelectedDraft(d)}
                    >
                      <ListItemText
                        primary={d.subject || `开发信 #${d.id}`}
                        secondary={new Date(d.created_at).toLocaleDateString('zh-CN')}
                      />
                    </ListItemButton>
                    <Divider />
                  </React.Fragment>
                ))}
              </List>
            </Paper>
          )}
        </Grid>

        {/* Right panel: email editor */}
        <Grid item xs={12} md={8}>
          <EmailEditor draft={selectedDraft} onSave={handleSave} />
        </Grid>
      </Grid>
    </Box>
  );
};

export default EmailDraftPage;
