/** Customer table component — displays a list of customers with status badges. */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Tooltip,
  Typography,
  Box,
} from '@mui/material';
import VisibilityIcon from '@mui/icons-material/Visibility';
import type { Lead } from '../types';
import StatusBadge from './StatusBadge';
import { formatDate, formatUrl } from '../utils/formatters';

interface CustomerTableProps {
  customers: Lead[];
  onViewDetail?: (id: number) => void;
}

const CustomerTable: React.FC<CustomerTableProps> = ({ customers, onViewDetail }) => {
  const navigate = useNavigate();

  const handleView = (id: number) => {
    if (onViewDetail) {
      onViewDetail(id);
    } else {
      navigate(`/customers/${id}`);
    }
  };

  if (customers.length === 0) {
    return (
      <Paper sx={{ p: 4, textAlign: 'center' }}>
        <Typography color="text.secondary">暂无客户数据</Typography>
      </Paper>
    );
  }

  return (
    <TableContainer component={Paper}>
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell sx={{ fontWeight: 'bold' }}>公司名称</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }}>国家</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }}>行业</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }}>网站</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }}>状态</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }}>更新时间</TableCell>
            <TableCell sx={{ fontWeight: 'bold' }} align="center">操作</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {customers.map((customer) => (
            <TableRow key={customer.id} hover>
              <TableCell>
                <Typography variant="body2" sx={{ fontWeight: 500 }}>
                  {customer.company_name}
                </Typography>
              </TableCell>
              <TableCell>{customer.country || '-'}</TableCell>
              <TableCell>{customer.industry || '-'}</TableCell>
              <TableCell>
                <Typography variant="body2" noWrap sx={{ maxWidth: 180 }}>
                  {formatUrl(customer.website)}
                </Typography>
              </TableCell>
              <TableCell>
                <StatusBadge status={customer.status} />
              </TableCell>
              <TableCell>{formatDate(customer.updated_at, 'YYYY-MM-DD')}</TableCell>
              <TableCell align="center">
                <Tooltip title="查看详情">
                  <IconButton size="small" onClick={() => handleView(customer.id)}>
                    <VisibilityIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
};

export default CustomerTable;
