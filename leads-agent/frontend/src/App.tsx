import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material';
import Layout from './components/Layout';
import LeadDiscovery from './pages/LeadDiscovery';
import CompanyReport from './pages/CompanyReport';
import EmailDraftPage from './pages/EmailDraftPage';
import CustomerDetail from './pages/CustomerDetail';
import ProductSettings from './pages/ProductSettings';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#9c27b0',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: [
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Roboto',
      '"Helvetica Neue"',
      'Arial',
      'sans-serif',
    ].join(','),
  },
});

const App: React.FC = () => {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/leads" replace />} />
          <Route path="/leads" element={<LeadDiscovery />} />
          <Route path="/leads/:id/report" element={<CompanyReport />} />
          <Route path="/leads/:id/email" element={<EmailDraftPage />} />
          <Route path="/customers" element={<CustomerDetail />} />
          <Route path="/customers/:id" element={<CustomerDetail />} />
          <Route path="/settings" element={<ProductSettings />} />
        </Routes>
      </Layout>
    </ThemeProvider>
  );
};

export default App;
