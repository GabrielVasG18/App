import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/layout/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import Input from '../../components/ui/Input';
import { PlusIcon, PencilIcon, TrashIcon, EyeIcon, EnvelopeIcon, PhoneIcon, ArrowLeftIcon } from '@heroicons/react/24/outline';
import { customerService } from '../../services/api';

const CustomersPage = () => {
  const navigate = useNavigate();
  const [customers, setCustomers] = useState([]);

  const [showForm, setShowForm] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState(null);
  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    status: 'Ativo'
  });

  // Carregar clientes ao montar o componente
  useEffect(() => {
    const loadCustomers = async () => {
      try {
        const customersData = await customerService.getMyCustomers();
        setCustomers(customersData);
      } catch (error) {
        console.error('Erro ao carregar clientes:', error);
        setCustomers([]);
      }
    };

    loadCustomers();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      const customerData = {
        name: formData.name,
        email: formData.email || null,
        phone: formData.phone || null,
        is_active: formData.status === 'Ativo'
      };

      if (editingCustomer) {
        // Atualizar cliente existente
        const updatedCustomer = await customerService.updateCustomer(editingCustomer.id, customerData);
        setCustomers(customers.map(customer => 
          customer.id === editingCustomer.id ? updatedCustomer : customer
        ));
      } else {
        // Criar novo cliente
        const newCustomer = await customerService.createCustomer(customerData);
        setCustomers([...customers, newCustomer]);
      }
      
      // Limpar formulário
      setFormData({ name: '', email: '', phone: '', status: 'Ativo' });
      setShowForm(false);
      setEditingCustomer(null);
      
    } catch (error) {
      console.error('Erro ao salvar cliente:', error);
      alert('Erro ao salvar cliente. Tente novamente.');
    }
  };

  const handleEdit = (customer) => {
    setEditingCustomer(customer);
    setFormData({
      name: customer.name,
      email: customer.email || '',
      phone: customer.phone || '',
      status: customer.is_active ? 'Ativo' : 'Inativo'
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Tem certeza que deseja excluir este cliente?')) {
      try {
        await customerService.deleteCustomer(id);
        setCustomers(customers.filter(customer => customer.id !== id));
      } catch (error) {
        console.error('Erro ao excluir cliente:', error);
        alert('Erro ao excluir cliente. Tente novamente.');
      }
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center space-y-4 sm:space-y-0">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Clientes</h1>
            <p className="text-gray-600 text-sm sm:text-base">Gerencie seus clientes e suas informações</p>
          </div>
          <Button
            onClick={() => setShowForm(true)}
            className="flex items-center justify-center space-x-2 w-full sm:w-auto"
          >
            <PlusIcon className="w-5 h-5" />
            <span>Novo Cliente</span>
          </Button>
        </div>


        {/* Form Modal */}
        {showForm && (
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>
                  {editingCustomer ? 'Editar Cliente' : 'Novo Cliente'}
                </CardTitle>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setShowForm(false);
                    setEditingCustomer(null);
                    setFormData({ name: '', email: '', phone: '', address: '' });
                  }}
                  className="flex items-center space-x-2"
                >
                  <ArrowLeftIcon className="w-4 h-4" />
                  <span>Voltar</span>
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Input
                    label="Nome Completo"
                    name="name"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                  />
                  <Input
                    label="Email"
                    name="email"
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    required
                  />
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Input
                    label="Telefone"
                    name="phone"
                    value={formData.phone}
                    onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  />
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Status
                    </label>
                    <select
                      value={formData.status}
                      onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="Ativo">Ativo</option>
                      <option value="Inativo">Inativo</option>
                    </select>
                  </div>
                </div>
                <div className="flex flex-col sm:flex-row space-y-3 sm:space-y-0 sm:space-x-3">
                  <Button type="submit" className="w-full sm:w-auto">
                    {editingCustomer ? 'Atualizar' : 'Criar'}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    className="w-full sm:w-auto"
                    onClick={() => {
                      setShowForm(false);
                      setEditingCustomer(null);
                      setFormData({ name: '', email: '', phone: '', status: 'Ativo' });
                    }}
                  >
                    Cancelar
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        )}

        {/* Customers Table - Only show when not creating/editing */}
        {!showForm && (
          <Card>
            <CardContent className="p-0">
              {/* Desktop Table */}
              <div className="hidden lg:block overflow-x-auto">
                <table className="w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50 table-header">
                    <tr>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '18%'}}>
                        Cliente
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider" style={{width: '30%'}}>
                        Contato
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '10%'}}>
                        Pedidos
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '12%'}}>
                        Total Gasto
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '15%'}}>
                        Último Pedido
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '8%'}}>
                        Status
                      </th>
                      <th className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap" style={{width: '7%'}}>
                        Ações
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {customers.map((customer) => (
                      <tr key={customer.id}>
                        <td className="px-2 py-3 whitespace-nowrap text-center" style={{width: '18%'}}>
                          <div className="text-sm font-medium text-gray-900 truncate">
                            {customer.name}
                          </div>
                        </td>
                        <td className="px-2 py-3 text-center" style={{width: '30%'}}>
                          <div className="space-y-1 text-center">
                            <div className="flex items-center justify-center text-sm text-gray-900">
                              <EnvelopeIcon className="w-4 h-4 mr-2 text-gray-400 flex-shrink-0" />
                              <span className="truncate">{customer.email}</span>
                            </div>
                            {customer.phone && (
                              <div className="flex items-center justify-center text-sm text-gray-500">
                                <PhoneIcon className="w-4 h-4 mr-2 text-gray-400 flex-shrink-0" />
                                <span className="truncate">{customer.phone}</span>
                              </div>
                            )}
                          </div>
                        </td>
                        <td className="px-2 py-3 whitespace-nowrap text-sm text-gray-900 text-center" style={{width: '10%'}}>
                          0
                        </td>
                        <td className="px-2 py-3 whitespace-nowrap text-sm text-gray-900 text-center" style={{width: '12%'}}>
                          R$ 0,00
                        </td>
                        <td className="px-2 py-3 whitespace-nowrap text-sm text-gray-900 text-center" style={{width: '15%'}}>
                          -
                        </td>
                        <td className="px-2 py-3 whitespace-nowrap text-center" style={{width: '8%'}}>
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          customer.is_active 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {customer.is_active ? 'Ativo' : 'Inativo'}
                        </span>
                        </td>
                        <td className="px-2 py-3 whitespace-nowrap text-sm font-medium text-center" style={{width: '7%'}}>
                          <div className="flex space-x-1 justify-center">
                            <button
                              onClick={() => setSelectedCustomer(customer)}
                              className="text-primary-600 hover:text-primary-900 p-1"
                            >
                              <EyeIcon className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => handleEdit(customer)}
                              className="text-primary-600 hover:text-primary-900 p-1"
                            >
                              <PencilIcon className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => handleDelete(customer.id)}
                              className="text-red-600 hover:text-red-900 p-1"
                            >
                              <TrashIcon className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Mobile Cards */}
              <div className="lg:hidden">
                {customers.length === 0 ? (
                  <div className="text-center py-8 text-gray-500">
                    <p>Nenhum cliente cadastrado</p>
                  </div>
                ) : (
                  <div className="space-y-4 p-4">
                    {customers.map((customer) => (
                      <div key={customer.id} className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
                        <div className="flex justify-between items-start mb-3">
                          <div className="flex-1 min-w-0">
                            <h3 className="text-lg font-medium text-gray-900 truncate">
                              {customer.name}
                            </h3>
                            <div className="mt-1 space-y-1">
                              <div className="flex items-center text-sm text-gray-600">
                                <EnvelopeIcon className="w-4 h-4 mr-2 text-gray-400 flex-shrink-0" />
                                <span className="truncate">{customer.email}</span>
                              </div>
                              {customer.phone && (
                                <div className="flex items-center text-sm text-gray-600">
                                  <PhoneIcon className="w-4 h-4 mr-2 text-gray-400 flex-shrink-0" />
                                  <span className="truncate">{customer.phone}</span>
                                </div>
                              )}
                            </div>
                          </div>
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ml-2 ${
                          customer.is_active 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {customer.is_active ? 'Ativo' : 'Inativo'}
                        </span>
                        </div>
                        
                        <div className="grid grid-cols-2 gap-4 mb-3 text-sm">
                          <div>
                            <span className="text-gray-500">Pedidos:</span>
                            <span className="ml-1 font-medium">0</span>
                          </div>
                          <div>
                            <span className="text-gray-500">Total Gasto:</span>
                            <span className="ml-1 font-medium">R$ 0,00</span>
                          </div>
                        </div>
                        
                        <div className="text-sm text-gray-500 mb-3">
                          <span>Último Pedido: </span>
                          <span className="font-medium">Nenhum</span>
                        </div>
                        
                        <div className="flex space-x-2">
                          <button
                            onClick={() => setSelectedCustomer(customer)}
                            className="flex-1 bg-blue-50 text-blue-600 hover:bg-blue-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            <EyeIcon className="w-4 h-4 inline mr-1" />
                            Ver
                          </button>
                          <button
                            onClick={() => handleEdit(customer)}
                            className="flex-1 bg-gray-50 text-gray-600 hover:bg-gray-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            <PencilIcon className="w-4 h-4 inline mr-1" />
                            Editar
                          </button>
                          <button
                            onClick={() => handleDelete(customer.id)}
                            className="flex-1 bg-red-50 text-red-600 hover:bg-red-100 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                          >
                            <TrashIcon className="w-4 h-4 inline mr-1" />
                            Excluir
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Customer Details Modal */}
        {selectedCustomer && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <Card className="w-full max-w-2xl mx-4">
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle>Detalhes do Cliente</CardTitle>
                  <button
                    onClick={() => setSelectedCustomer(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Informações Pessoais</h4>
                    <div className="space-y-2">
                      <p><span className="font-medium">Nome:</span> {selectedCustomer.name}</p>
                      <p><span className="font-medium">Email:</span> {selectedCustomer.email}</p>
                      <p><span className="font-medium">Telefone:</span> {selectedCustomer.phone || 'Não informado'}</p>
                    </div>
                  </div>
                  
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Estatísticas</h4>
                    <div className="space-y-2">
                      <p><span className="font-medium">Total de Pedidos:</span> {selectedCustomer.totalOrders}</p>
                      <p><span className="font-medium">Total Gasto:</span> R$ {selectedCustomer.totalSpent.toFixed(2)}</p>
                      <p><span className="font-medium">Último Pedido:</span> {selectedCustomer.lastOrder ? new Date(selectedCustomer.lastOrder).toLocaleDateString('pt-BR') : 'Nenhum'}</p>
                    </div>
                  </div>
                </div>

                <div className="border-t pt-4">
                  <div className="flex justify-between items-center">
                    <span className="font-medium">Status:</span>
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      selectedCustomer.status === 'Ativo' 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {selectedCustomer.status}
                    </span>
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

export default CustomersPage;
