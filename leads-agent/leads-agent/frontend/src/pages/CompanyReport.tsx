/** Company Report page — display background check report and generate email. */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import EmailIcon from '@mui/icons-material/Email';

/** AI 引擎选项 */
const ENGINE_OPTIONS = [
  { value: 'openai', label: 'OpenAI GPT-4o' },
  { value: 'gemini', label: 'Gemini 2.5 Flash' },
] as const;
import CompanyInfoPanel from '../components/CompanyInfoPanel';
import { getLead, investigateLead } from '../api/leads';
import { getCompanyByLead, exportCompanyReport } from '../api/companies';
import type { Lead, Company } from '../types';

const CompanyReport: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [lead, setLead] = useState<Lead | null>(null);
  const [company, setCompany] = useState<Company | null>(null);
  const [loading, setLoading] = useState(true);
  const [investigating, setInvestigating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [engine, setEngine] = useState('gemini');

  const leadId = parseInt(id || '0', 10);

  useEffect(() => {
    loadData();
  }, [leadId]);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const leadRes = await getLead(leadId);
      if (leadRes.code === 0 && leadRes.data) {
        setLead(leadRes.data as any);
      } else {
        setError(leadRes.message || '线索不存在');
        setLoading(false);
        return;
      }

      const companyRes = await getCompanyByLead(leadId);
      if (companyRes.code === 0 && companyRes.data) {
        setCompany(companyRes.data as any);
      }
    } catch (err: any) {
      setError(err.message || '加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleInvestigate = async () => {
    setInvestigating(true);
    try {
      const res = await investigateLead(leadId, engine);
      if (res.code === 0) {
        await loadData();
      } else {
        setError(res.message || '背调失败');
      }
    } catch (err: any) {
      setError(err.message || '背调失败');
    } finally {
      setInvestigating(false);
    }
  };

  const handleExport = async (companyId: number) => {
    try {
      const res = await exportCompanyReport(companyId);
      if (res.code === 0 && res.data) {
        const data = res.data as any;
        const blob = new Blob([data.markdown], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${data.company_name}_report.md`;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err: any) {
      setError(err.message || '导出失败');
    }
  };

  const handleGenerateEmail = () => {
    navigate(`/leads/${leadId}/email`);
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error && !lead) {
    return (
      <Box sx={{ py: 4 }}>
        <Alert severity="error">{error}</Alert>
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
          客户背调报告
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          {!company && (
            <>
              <FormControl size="small" sx={{ minWidth: 160 }}>
                <InputLabel>AI 引擎</InputLabel>
                <Select
                  value={engine}
                  label="AI 引擎"
                  onChange={(e) => setEngine(e.target.value)}
                >
                  {ENGINE_OPTIONS.map((opt) => (
                    <MenuItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
              <Button
                variant="contained"
                onClick={handleInvestigate}
                disabled={investigating}
              >
                {investigating ? '背调中...' : '开始背调'}
              </Button>
            </>
          )}
          {company && (
            <Button
              variant="contained"
              startIcon={<EmailIcon />}
              onClick={handleGenerateEmail}
            >
              生成开发信
            </Button>
          )}
        </Box>
      </Box>

      {error && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {company && lead ? (
        <CompanyInfoPanel
          company={company}
          companyName={lead.company_name}
          onExport={handleExport}
        />
      ) : (
        <Alert severity="info" sx={{ mt: 2 }}>
          尚未进行背调，请点击"开始背调"按钮
        </Alert>
      )}
    </Box>
  );
};

export default CompanyReport;
