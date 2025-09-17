import React from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Layout from '../../components/layout/Layout';
import { 
  ArrowTrendingUpIcon,
  UsersIcon,
  ShoppingBagIcon,
  CurrencyDollarIcon
} from '@heroicons/react/24/outline';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';

// Registrar componentes do Chart.js
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const DashboardPage = () => {
  const { user } = useAuth();
  

  // Dados para o gráfico de status de pedidos (Doughnut)
  const orderStatusData = {
    labels: ['Pendentes', 'Cancelados', 'Entregues', 'Reembolsados'],
    datasets: [
      {
        data: [0, 0, 0, 0],
        backgroundColor: [
          '#F59E0B', // yellow-500 (pendente)
          '#EF4444', // red-500 (cancelado)
          '#10B981', // green-500 (entregue)
          '#000000'  // black (reembolsado)
        ],
        borderColor: [
          '#D97706', // yellow-600 (pendente)
          '#DC2626', // red-600 (cancelado)
          '#059669', // green-600 (entregue)
          '#000000'  // black (reembolsado)
        ],
        borderWidth: 2,
        hoverOffset: 4
      }
    ]
  };

  // Dados para o gráfico de vendas do dia (Bar)
  const dailySalesData = {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00'],
    datasets: [
      {
        label: 'Vendas (R$)',
        data: [0, 0, 0, 0, 0, 0, 0],
        backgroundColor: 'rgba(59, 130, 246, 0.7)', // primary-500 com transparência
        borderColor: 'rgba(37, 99, 235, 1)', // primary-600
        borderWidth: 1,
        borderRadius: 4,
        borderSkipped: false,
      }
    ]
  };

  // Opções para o gráfico de barras
  const barOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        titleColor: '#374151',
        bodyColor: '#6B7280',
        borderColor: '#E5E7EB',
        borderWidth: 1,
        cornerRadius: 8,
        displayColors: false,
        callbacks: {
          title: function() {
            return '';
          },
          label: function(context) {
            return `Vendas: R$ ${context.parsed.y.toLocaleString('pt-BR')}`;
          }
        }
      }
    },
    scales: {
      x: {
        grid: {
          display: false
        },
        ticks: {
          color: '#6B7280',
          font: {
            size: 12
          }
        }
      },
      y: {
        grid: {
          color: '#F3F4F6',
          drawBorder: false
        },
        ticks: {
          color: '#6B7280',
          font: {
            size: 12
          },
          callback: function(value) {
            return `R$ ${value}`;
          }
        }
      }
    }
  };

  // Opções para o gráfico de donut
  const doughnutOptions = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: '60%',
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          padding: 20,
          usePointStyle: true,
          pointStyle: 'circle',
          font: {
            size: 12
          },
          color: '#374151'
        }
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        titleColor: '#374151',
        bodyColor: '#6B7280',
        borderColor: '#E5E7EB',
        borderWidth: 1,
        cornerRadius: 8,
        displayColors: true,
        callbacks: {
          label: function(context) {
            return `${context.label}: ${context.parsed} pedidos`;
          }
        }
      }
    }
  };

  return (
    <Layout>
      <div className="space-y-4 sm:space-y-6 max-w-full px-2 sm:px-0">
        {/* Header */}
        <div className="px-1">
          <h1 className="text-xl sm:text-2xl lg:text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1 text-xs sm:text-sm lg:text-base">
            Bem-vindo de volta, {user?.full_name || user?.username}! Aqui está um resumo do seu negócio.
          </p>
        </div>


        {/* KPIs Profissionais */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 sm:gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <ArrowTrendingUpIcon className="w-5 h-5 mr-2 text-primary-600" />
                Performance de Vendas
              </CardTitle>
              <CardDescription>
                Métricas de conversão e performance
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 sm:space-y-4">
                <div className="flex items-center justify-between p-2 sm:p-3 bg-gray-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-gray-700 font-medium truncate">Taxa de Conversão</p>
                    <p className="text-xs text-gray-600">Últimos 30 dias</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-gray-900">0%</p>
                    <p className="text-xs text-gray-600">0% vs mês anterior</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-between p-2 sm:p-3 bg-primary-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-primary-700 font-medium truncate">Ticket Médio</p>
                    <p className="text-xs text-primary-600">Valor por pedido</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-primary-800">R$ 0</p>
                    <p className="text-xs text-primary-600">R$ 0 vs mês anterior</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-between p-2 sm:p-3 bg-secondary-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-secondary-700 font-medium truncate">Taxa de Recompra</p>
                    <p className="text-xs text-secondary-600">Clientes que retornam</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-secondary-800">0%</p>
                    <p className="text-xs text-secondary-600">0% vs mês anterior</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <UsersIcon className="w-5 h-5 mr-2 text-primary-600" />
                Análise de Clientes
              </CardTitle>
              <CardDescription>
                Comportamento e segmentação
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 sm:space-y-4">
                <div className="flex items-center justify-between p-2 sm:p-3 bg-primary-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-primary-700 font-medium truncate">Novos Clientes</p>
                    <p className="text-xs text-primary-600">Este mês</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-primary-800">0</p>
                    <p className="text-xs text-primary-600">0 vs mês anterior</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-between p-2 sm:p-3 bg-gray-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-gray-700 font-medium truncate">Taxa de Abandono</p>
                    <p className="text-xs text-gray-600">Carrinho abandonado</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-gray-900">0%</p>
                    <p className="text-xs text-gray-600">0% vs mês anterior</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-between p-2 sm:p-3 bg-secondary-50 rounded-lg">
                  <div className="min-w-0 flex-1">
                    <p className="text-xs sm:text-sm text-secondary-700 font-medium truncate">LTV Médio</p>
                    <p className="text-xs text-secondary-600">Valor vitalício do cliente</p>
                  </div>
                  <div className="text-right ml-2">
                    <p className="text-lg sm:text-2xl font-bold text-secondary-800">R$ 0</p>
                    <p className="text-xs text-secondary-600">R$ 0 vs mês anterior</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 sm:gap-6">
          {/* Gráfico de Status de Pedidos */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <ShoppingBagIcon className="w-5 h-5 mr-2 text-primary-600" />
                Status dos Pedidos
              </CardTitle>
              <CardDescription>
                Distribuição dos pedidos por status
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-60 sm:h-80">
                <Doughnut data={orderStatusData} options={doughnutOptions} />
              </div>
              <div className="mt-3 sm:mt-4 grid grid-cols-2 gap-2 sm:gap-4">
                {orderStatusData.labels.map((label, index) => (
                  <div key={index} className="flex items-center space-x-1 sm:space-x-2">
                    <div 
                      className="w-2 h-2 sm:w-3 sm:h-3 rounded-full flex-shrink-0" 
                      style={{ backgroundColor: orderStatusData.datasets[0].backgroundColor[index] }}
                    />
                    <span className="text-xs sm:text-sm text-gray-600 truncate">{label}</span>
                    <span className="text-xs sm:text-sm font-medium text-gray-900">
                      {orderStatusData.datasets[0].data[index]}
                    </span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Gráfico de Vendas do Dia */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <CurrencyDollarIcon className="w-5 h-5 mr-2 text-primary-600" />
                Vendas do Dia
              </CardTitle>
              <CardDescription>
                Evolução das vendas ao longo do dia
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-60 sm:h-80">
                <Bar data={dailySalesData} options={barOptions} />
              </div>
              <div className="mt-3 sm:mt-4 flex flex-col sm:flex-row justify-between items-start sm:items-center space-y-2 sm:space-y-0">
                <div>
                  <p className="text-xs sm:text-sm text-gray-600">Total do Dia</p>
                  <p className="text-lg sm:text-2xl font-bold text-gray-900">
                    R$ {dailySalesData.datasets[0].data.reduce((sum, value) => sum + value, 0).toLocaleString('pt-BR')}
                  </p>
                </div>
                <div className="text-left sm:text-right">
                  <p className="text-xs sm:text-sm text-gray-600">Pico de Vendas</p>
                  <p className="text-base sm:text-lg font-semibold text-primary-600">
                    R$ {Math.max(...dailySalesData.datasets[0].data).toLocaleString('pt-BR')}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </Layout>
  );
};

export default DashboardPage;
