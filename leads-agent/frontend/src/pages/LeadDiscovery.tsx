/** Lead Discovery page — search for potential customers and view results. */

import React, { useState } from 'react';
import {
  Box,
  Typography,
  Snackbar,
  Alert,
  Pagination,
  CircularProgress,
} from '@mui/material';
import LeadSearchForm from '../components/LeadSearchForm';
import LeadCard from '../components/LeadCard';
import useLeadStore from '../stores/leadStore';
import type { LeadSearchRequest } from '../types';
import { investigateLead } from '../api/leads';

const LeadDiscovery: React.FC = () => {
  const { leads, total, page, pageSize, loading, error, lastSearchEngine, searchLeads, fetchLeads, deleteLead, clearError } =
    useLeadStore();
  const [investigatingId, setInvestigatingId] = useState<number | null>(null);
  const [snackMsg, setSnackMsg] = useState('');

  const handleSearch = async (params: LeadSearchRequest) => {
    await searchLeads(params);
  };

  const handleInvestigate = async (id: number) => {
    setInvestigatingId(id);
    try {
      const response = await investigateLead(id, lastSearchEngine);
      if (response.code === 0) {
        setSnackMsg('背调完成！');
        await fetchLeads(page, pageSize);
      } else {
        setSnackMsg(response.message || '背调失败');
      }
    } catch (err: any) {
      setSnackMsg(err.message || '背调失败');
    } finally {
      setInvestigatingId(null);
    }
  };

  const handleDelete = async (id: number) => {
    await deleteLead(id);
    setSnackMsg('线索已删除');
  };

  const handlePageChange = (_: React.ChangeEvent<unknown>, newPage: number) => {
    fetchLeads(newPage, pageSize);
  };

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 'bold' }}>
        线索发现
      </Typography>

      <LeadSearchForm onSearch={handleSearch} loading={loading} />

      {error && (
        <Alert severity="error" onClose={clearError} sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress />
        </Box>
      )}

      {!loading && leads.length > 0 && (
        <>
          {leads.map((lead) => (
            <LeadCard
              key={lead.id}
              lead={lead}
              onInvestigate={handleInvestigate}
              onDelete={handleDelete}
              investigating={investigatingId === lead.id}
            />
          ))}

          {total > pageSize && (
            <Box sx={{ display: 'flex', justifyContent: 'center', mt: 3 }}>
              <Pagination
                count={Math.ceil(total / pageSize)}
                page={page}
                onChange={handlePageChange}
                color="primary"
              />
            </Box>
          )}
        </>
      )}

      {!loading && leads.length === 0 && total === 0 && (
        <Box sx={{ textAlign: 'center', py: 8 }}>
          <Typography color="text.secondary">
            搜索潜在客户，开始您的开发之旅
          </Typography>
        </Box>
      )}

      <Snackbar
        open={!!snackMsg}
        autoHideDuration={3000}
        onClose={() => setSnackMsg('')}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={() => setSnackMsg('')} severity="success" sx={{ width: '100%' }}>
          {snackMsg}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default LeadDiscovery;
