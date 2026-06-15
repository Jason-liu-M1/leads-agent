/** Company information panel component — displays background check results. */

import React from 'react';
import {
  Paper,
  Typography,
  Box,
  Chip,
  Divider,
  Button,
  Table,
  TableBody,
  TableRow,
  TableCell,
} from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';
import BusinessIcon from '@mui/icons-material/Business';
import type { Company } from '../types';

interface CompanyInfoPanelProps {
  company: Company;
  companyName: string;
  onExport?: (companyId: number) => void;
}

const CompanyInfoPanel: React.FC<CompanyInfoPanelProps> = ({ company, companyName, onExport }) => {
  const infoRows = [
    { label: '公司概览', value: company.overview },
    { label: '主营产品/服务', value: company.products },
    { label: '公司规模', value: company.scale },
    { label: '总部所在地', value: company.headquarters },
    { label: '成立年份', value: company.founded_year },
  ].filter((row) => row.value);

  return (
    <Paper sx={{ p: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <BusinessIcon color="primary" />
          <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
            {companyName} — 背调报告
          </Typography>
        </Box>
        {onExport && (
          <Button
            size="small"
            variant="outlined"
            startIcon={<DownloadIcon />}
            onClick={() => onExport(company.id)}
          >
            导出报告
          </Button>
        )}
      </Box>

      <Divider sx={{ mb: 2 }} />

      <Table size="small">
        <TableBody>
          {infoRows.map((row) => (
            <TableRow key={row.label}>
              <TableCell sx={{ fontWeight: 'bold', width: 140, verticalAlign: 'top' }}>
                {row.label}
              </TableCell>
              <TableCell>{row.value}</TableCell>
            </TableRow>
          ))}
          {company.key_contacts && (
            <TableRow>
              <TableCell sx={{ fontWeight: 'bold', verticalAlign: 'top' }}>关键联系人</TableCell>
              <TableCell>
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  {(() => {
                    try {
                      const contacts = JSON.parse(company.key_contacts);
                      return Array.isArray(contacts)
                        ? contacts.map((c: any, i: number) => (
                            <Chip
                              key={i}
                              label={`${c.name || 'Unknown'}${c.title ? ` - ${c.title}` : ''}`}
                              size="small"
                              variant="outlined"
                            />
                          ))
                        : company.key_contacts;
                    } catch {
                      return company.key_contacts;
                    }
                  })()}
                </Box>
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>

      {company.scraped_at && (
        <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
          背调时间: {new Date(company.scraped_at).toLocaleString('zh-CN')}
        </Typography>
      )}
    </Paper>
  );
};

export default CompanyInfoPanel;
