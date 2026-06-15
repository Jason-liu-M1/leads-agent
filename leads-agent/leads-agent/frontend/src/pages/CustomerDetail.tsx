/** Customer Detail page — customer info, follow-up timeline, and add follow-up. */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Grid,
  Paper,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  CircularProgress,
  Alert,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import EmailIcon from '@mui/icons-material/Email';
import ExploreIcon from '@mui/icons-material/Explore';
import FollowUpTimeline from '../components/FollowUpTimeline';
import StatusBadge from '../components/StatusBadge';
import { getLead, investigateLead } from '../api/leads';
import { getFollowUps, createFollowUp, updateFollowUp } from '../api/followUps';
import { updateCustomerStatus } from '../api/crm';
import type { Lead, FollowUp } from '../types';

// Valid statuses for status change dropdown
const STATUS_OPTIONS = [
  { value: 'pending', label: '待处理' },
  { value: 'investigated', label: '已背调' },
  { value: 'contacted', label: '已联系' },
  { value: 'negotiating', label: '谈判中' },
  { value: 'closed_won', label: '已成交' },
  { value: 'closed_lost', label: '已流失' },
];

/** AI engine options for investigation */
const INVESTIGATE_ENGINE_OPTIONS = [
  { value: 'openai', label: 'OpenAI GPT-4o' },
  { value: 'gemini', label: 'Gemini 2.5 Flash' },
] as const;

const CustomerDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const leadId = parseInt(id || '0', 10);

  const [lead, setLead] = useState<Lead | null>(null);
  const [followUps, setFollowUps] = useState<FollowUp[]>([]);
  const [tabValue, setTabValue] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [investigateEngine, setInvestigateEngine] = useState('gemini');

  // Follow-up dialog state
  const [dialogOpen, setDialogOpen] = useState(false);
  const [scheduledAt, setScheduledAt] = useState('');
  const [followUpNote, setFollowUpNote] = useState('');

  useEffect(() => {
    loadData();
  }, [leadId]);

  const loadData = async () => {
    setLoading(true);
    try {
      const leadRes = await getLead(leadId);
      if (leadRes.code === 0 && leadRes.data) {
        setLead(leadRes.data as any);
      } else {
        setError('客户不存在');
      }

      const fuRes = await getFollowUps(leadId);
      if (fuRes.code === 0 && fuRes.data) {
        setFollowUps((fuRes.data as any) || []);
      }
    } catch (err: any) {
      setError(err.message || '加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAddFollowUp = async () => {
    if (!scheduledAt) return;
    try {
      const res = await createFollowUp(leadId, {
        scheduled_at: scheduledAt,
        note: followUpNote || undefined,
      });
      if (res.code === 0) {
        setDialogOpen(false);
        setScheduledAt('');
        setFollowUpNote('');
        await loadData();
      }
    } catch (err: any) {
      setError(err.message || '创建跟进失败');
    }
  };

  const handleMarkComplete = async (followUpId: number) => {
    try {
      await updateFollowUp(followUpId, { is_completed: true } as any);
      await loadData();
    } catch (err: any) {
      setError(err.message || '操作失败');
    }
  };

  const handleStatusChange = async (newStatus: string) => {
    try {
      await updateCustomerStatus(leadId, newStatus);
      if (lead) {
        setLead({ ...lead, status: newStatus as any });
      }
    } catch (err: any) {
      setError(err.message || '状态更新失败');
    }
  };

  const handleInvestigate = async () => {
    try {
      await investigateLead(leadId, investigateEngine);
      await loadData();
    } catch (err: any) {
      setError(err.message || '背调失败');
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  // If no ID in URL, show customer list view
  if (!id) {
    return <CustomerListPage />;
  }

  if (!lead) {
    return (
      <Box sx={{ py: 4 }}>
        <Alert severity="error">{error || '客户不存在'}</Alert>
      </Box>
    );
  }

  return (
    <Box>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
            {lead.company_name}
          </Typography>
          <StatusBadge status={lead.status} />
        </Box>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          <FormControl size="small" sx={{ minWidth: 160 }}>
            <InputLabel>AI 引擎</InputLabel>
            <Select
              value={investigateEngine}
              label="AI 引擎"
              onChange={(e) => setInvestigateEngine(e.target.value)}
            >
              {INVESTIGATE_ENGINE_OPTIONS.map((opt) => (
                <MenuItem key={opt.value} value={opt.value}>
                  {opt.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <Button
            variant="outlined"
            startIcon={<ExploreIcon />}
            onClick={handleInvestigate}
          >
            背调
          </Button>
          <Button
            variant="contained"
            startIcon={<EmailIcon />}
            onClick={() => navigate(`/leads/${leadId}/email`)}
          >
            生成开发信
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Left: Customer info + status */}
        <Grid item xs={12} md={5}>
          <Paper sx={{ p: 3, mb: 2 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>客户信息</Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              {lead.country && <Typography variant="body2"><strong>国家:</strong> {lead.country}</Typography>}
              {lead.industry && <Typography variant="body2"><strong>行业:</strong> {lead.industry}</Typography>}
              {lead.website && <Typography variant="body2"><strong>网站:</strong> {lead.website}</Typography>}
              {lead.contact_name && <Typography variant="body2"><strong>联系人:</strong> {lead.contact_name}</Typography>}
              {lead.contact_email && <Typography variant="body2"><strong>邮箱:</strong> {lead.contact_email}</Typography>}
            </Box>

            <Box sx={{ mt: 2 }}>
              <FormControl size="small" fullWidth>
                <InputLabel>变更状态</InputLabel>
                <Select
                  value={lead.status}
                  label="变更状态"
                  onChange={(e) => handleStatusChange(e.target.value)}
                >
                  {STATUS_OPTIONS.map((opt) => (
                    <MenuItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Box>
          </Paper>

          <Button
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
            fullWidth
          >
            添加跟进
          </Button>
        </Grid>

        {/* Right: Follow-up timeline */}
        <Grid item xs={12} md={7}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>跟进记录</Typography>
            <FollowUpTimeline
              followUps={followUps}
              onMarkComplete={handleMarkComplete}
            />
          </Paper>
        </Grid>
      </Grid>

      {/* Add follow-up dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>添加跟进提醒</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
            <TextField
              label="跟进时间"
              type="datetime-local"
              value={scheduledAt}
              onChange={(e) => setScheduledAt(e.target.value)}
              fullWidth
              InputLabelProps={{ shrink: true }}
            />
            <TextField
              label="备注"
              value={followUpNote}
              onChange={(e) => setFollowUpNote(e.target.value)}
              multiline
              rows={3}
              fullWidth
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>取消</Button>
          <Button variant="contained" onClick={handleAddFollowUp} disabled={!scheduledAt}>
            确认
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

/** Customer list page — shown when no specific customer ID is in the URL. */
const CustomerListPage: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 'bold' }}>
        我的客户
      </Typography>
      <p style={{ color: '#666' }}>请从线索发现页面添加客户，或选择一个客户查看详情。</p>
    </Box>
  );
};

export default CustomerDetail;
