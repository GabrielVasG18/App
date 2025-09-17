import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/layout/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import { EyeIcon, TruckIcon, CheckCircleIcon, ArrowLeftIcon } from '@heroicons/react/24/outline';

const OrdersPage = () => {
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);

  const [selectedOrder, setSelectedOrder] = useState(null);

  const getStatusColor = (status) => {
    switch (status) {
      case 'Pendente':
        return 'bg-yellow-100 text-yellow-800';
      case 'Processando':
        return 'bg-blue-100 text-blue-800';
      case 'Enviado':
        return 'bg-purple-100 text-purple-800';
      case 'Entregue':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Pendente':
        return <div className="w-2 h-2 bg-yellow-500 rounded-full" />;
      case 'Processando':
        return <div className="w-2 h-2 bg-blue-500 rounded-full" />;
      case 'Enviado':
        return <TruckIcon className="w-4 h-4" />;
      case 'Entregue':
        return <CheckCircleIcon className="w-4 h-4" />;
      default:
        return <div className="w-2 h-2 bg-gray-500 rounded-full" />;
    }
  };

  const updateOrderStatus = (orderId, newStatus) => {
    setOrders(orders.map(order => 
      order.id === orderId 
        ? { ...order, status: newStatus }
        : order
    ));
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center space-y-4 sm:space-y-0">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Pedidos</h1>
            <p className="text-gray-600 text-sm sm:text-base">Gerencie os pedidos dos seus clientes</p>
          </div>
        </div>


        {/* Orders Table */}
        <Card>
          <CardContent className="p-0">
            {/* Desktop Table */}
            <div className="hidden lg:block overflow-x-auto">
              <table className="w-full divide-y divide-gray-200">
                <thead className="bg-gray-50 table-header">
                  <tr>
                    <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '12%'}}>
                      Pedido
                    </th>
                    <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '28%'}}>
                      Cliente
                    </th>
                    <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '15%'}}>
                      Data
                    </th>
                    <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '12%'}}>
                      Total
                    </th>
                    <th className="px-2 py-3 text-center text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '18%'}}>
                      Status
                    </th>
                    <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '15%'}}>
                      Ações
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {orders.map((order) => (
                    <tr key={order.id}>
                      <td className="px-2 py-3 whitespace-nowrap text-sm font-medium text-gray-900 text-center" style={{width: '12%'}}>
                        #{order.id}
                      </td>
                      <td className="px-2 py-3 text-center" style={{width: '28%'}}>
                        <div className="text-center">
                          <div className="text-sm font-medium text-gray-900 truncate">
                            {order.customer}
                          </div>
                          <div className="text-sm text-gray-500 truncate">
                            {order.email}
                          </div>
                        </div>
                      </td>
                      <td className="px-2 py-3 whitespace-nowrap text-sm text-gray-900 text-center" style={{width: '15%'}}>
                        {new Date(order.date).toLocaleDateString('pt-BR')}
                      </td>
                      <td className="px-2 py-3 whitespace-nowrap text-sm text-gray-900 text-center" style={{width: '12%'}}>
                        R$ {order.total.toFixed(2)}
                      </td>
                      <td className="px-2 py-3 whitespace-nowrap text-center" style={{width: '18%'}}>
                        <span className={`inline-flex items-center px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(order.status)}`}>
                          {getStatusIcon(order.status)}
                          <span className="ml-1">{order.status}</span>
                        </span>
                      </td>
                      <td className="px-2 py-3 whitespace-nowrap text-sm font-medium text-center" style={{width: '15%'}}>
                        <div className="flex space-x-1 justify-center">
                          <button
                            onClick={() => setSelectedOrder(order)}
                            className="text-primary-600 hover:text-primary-900 p-1"
                          >
                            <EyeIcon className="w-4 h-4" />
                          </button>
                          {order.status === 'Pendente' && (
                            <Button
                              size="sm"
                              className="text-xs px-2 py-1"
                              onClick={() => updateOrderStatus(order.id, 'Processando')}
                            >
                              Processar
                            </Button>
                          )}
                          {order.status === 'Processando' && (
                            <Button
                              size="sm"
                              className="text-xs px-2 py-1"
                              onClick={() => updateOrderStatus(order.id, 'Enviado')}
                            >
                              Enviar
                            </Button>
                          )}
                          {order.status === 'Enviado' && (
                            <Button
                              size="sm"
                              className="text-xs px-2 py-1"
                              onClick={() => updateOrderStatus(order.id, 'Entregue')}
                            >
                              Entregar
                            </Button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Mobile Cards */}
            <div className="lg:hidden">
              {orders.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <p>Nenhum pedido encontrado</p>
                </div>
              ) : (
                <div className="space-y-4 p-4">
                  {orders.map((order) => (
                    <div key={order.id} className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
                      <div className="flex justify-between items-start mb-3">
                        <div className="flex-1 min-w-0">
                          <h3 className="text-lg font-medium text-gray-900">
                            Pedido #{order.id}
                          </h3>
                          <div className="mt-1 space-y-1">
                            <div className="text-sm text-gray-900 font-medium">
                              {order.customer}
                            </div>
                            <div className="text-sm text-gray-600">
                              {order.email}
                            </div>
                          </div>
                        </div>
                        <span className={`inline-flex items-center px-2 py-1 text-xs font-semibold rounded-full ml-2 ${getStatusColor(order.status)}`}>
                          {getStatusIcon(order.status)}
                          <span className="ml-1">{order.status}</span>
                        </span>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 mb-3 text-sm">
                        <div>
                          <span className="text-gray-500">Data:</span>
                          <span className="ml-1 font-medium">{new Date(order.date).toLocaleDateString('pt-BR')}</span>
                        </div>
                        <div>
                          <span className="text-gray-500">Total:</span>
                          <span className="ml-1 font-medium">R$ {order.total.toFixed(2)}</span>
                        </div>
                      </div>
                      
                      <div className="flex space-x-2">
                        <button
                          onClick={() => setSelectedOrder(order)}
                          className="flex-1 bg-blue-50 text-blue-600 hover:bg-blue-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                        >
                          <EyeIcon className="w-4 h-4 inline mr-1" />
                          Ver
                        </button>
                        {order.status === 'Pendente' && (
                          <button
                            onClick={() => updateOrderStatus(order.id, 'Processando')}
                            className="flex-1 bg-yellow-50 text-yellow-600 hover:bg-yellow-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            Processar
                          </button>
                        )}
                        {order.status === 'Processando' && (
                          <button
                            onClick={() => updateOrderStatus(order.id, 'Enviado')}
                            className="flex-1 bg-blue-50 text-blue-600 hover:bg-blue-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            Enviar
                          </button>
                        )}
                        {order.status === 'Enviado' && (
                          <button
                            onClick={() => updateOrderStatus(order.id, 'Entregue')}
                            className="flex-1 bg-green-50 text-green-600 hover:bg-green-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            Entregar
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Order Details Modal */}
        {selectedOrder && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <Card className="w-full max-w-2xl mx-4">
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle>Detalhes do Pedido {selectedOrder.id}</CardTitle>
                  <button
                    onClick={() => setSelectedOrder(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-medium text-gray-900">Cliente</h4>
                    <p className="text-gray-600">{selectedOrder.customer}</p>
                    <p className="text-gray-600">{selectedOrder.email}</p>
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Data</h4>
                    <p className="text-gray-600">{new Date(selectedOrder.date).toLocaleDateString('pt-BR')}</p>
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">Itens do Pedido</h4>
                  <div className="space-y-2">
                    {selectedOrder.items.map((item, index) => (
                      <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                        <div>
                          <p className="font-medium">{item.name}</p>
                          <p className="text-sm text-gray-600">Qtd: {item.quantity}</p>
                        </div>
                        <p className="font-medium">R$ {(item.price * item.quantity).toFixed(2)}</p>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="border-t pt-4">
                  <div className="flex justify-between items-center">
                    <span className="text-lg font-semibold">Total:</span>
                    <span className="text-lg font-semibold">R$ {selectedOrder.total.toFixed(2)}</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default OrdersPage;
