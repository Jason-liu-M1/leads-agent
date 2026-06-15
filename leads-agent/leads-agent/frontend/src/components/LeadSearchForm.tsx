/** Lead search form component. */

import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Autocomplete,
  Grid,
  Paper,
  Typography,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import { COUNTRY_OPTIONS, INDUSTRY_OPTIONS } from '../utils/constants';
import type { LeadSearchRequest } from '../types';

interface LeadSearchFormProps {
  onSearch: (params: LeadSearchRequest) => void;
  loading?: boolean;
}

/** 搜索引擎选项 */
const SEARCH_ENGINE_OPTIONS = [
  { value: 'openai', label: 'OpenAI GPT-4o (推荐)' },
  { value: 'gemini', label: 'Gemini 2.5 Flash' },
  { value: 'bing', label: 'Bing Search' },
  { value: 'google', label: 'Google Search' },
  { value: 'auto', label: 'Auto (自动切换)' },
] as const;

const LeadSearchForm: React.FC<LeadSearchFormProps> = ({ onSearch, loading }) => {
  const [keywords, setKeywords] = useState('');
  const [country, setCountry] = useState<string | null>(null);
  const [industry, setIndustry] = useState<string | null>(null);
  const [source, setSource] = useState('openai');
  const [searchEngine, setSearchEngine] = useState('openai');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch({
      keywords: keywords || undefined,
      country: country || undefined,
      industry: industry || undefined,
      source,
      search_engine: searchEngine,
    });
  };

  return (
    <Paper sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" sx={{ mb: 2 }}>
        搜索潜在客户
      </Typography>
      <form onSubmit={handleSubmit}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="关键词"
              placeholder="例如：LED lighting manufacturer"
              value={keywords}
              onChange={(e) => setKeywords(e.target.value)}
              size="small"
            />
          </Grid>
          <Grid item xs={12} md={2}>
            <Autocomplete
              options={COUNTRY_OPTIONS}
              value={country}
              onChange={(_, val) => setCountry(val)}
              renderInput={(params) => (
                <TextField {...params} label="目标国家" size="small" />
              )}
              freeSolo
            />
          </Grid>
          <Grid item xs={12} md={2}>
            <Autocomplete
              options={INDUSTRY_OPTIONS}
              value={industry}
              onChange={(_, val) => setIndustry(val)}
              renderInput={(params) => (
                <TextField {...params} label="行业" size="small" />
              )}
              freeSolo
            />
          </Grid>
          <Grid item xs={12} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>AI 引擎</InputLabel>
              <Select
                value={searchEngine}
                label="AI 引擎"
                onChange={(e) => setSearchEngine(e.target.value)}
              >
                {SEARCH_ENGINE_OPTIONS.map((opt) => (
                  <MenuItem key={opt.value} value={opt.value}>
                    {opt.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <Button
              fullWidth
              type="submit"
              variant="contained"
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <SearchIcon />}
              disabled={loading}
              sx={{ height: 40 }}
            >
              {loading ? '搜索中' : '搜索'}
            </Button>
          </Grid>
        </Grid>
      </form>
    </Paper>
  );
};

export default LeadSearchForm;
