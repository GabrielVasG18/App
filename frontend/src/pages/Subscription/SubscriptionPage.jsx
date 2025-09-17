import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/layout/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import Button from '../../components/ui/Button';
import { CheckIcon, StarIcon, CreditCardIcon, ShieldCheckIcon, ArrowLeftIcon } from '@heroicons/react/24/outline';

const SubscriptionPage = () => {
  const navigate = useNavigate();
  const [currentPlan, setCurrentPlan] = useState('basic');
  const [isLoading, setIsLoading] = useState(false);

  const plans = [
    {
      id: 'basic',
      name: 'Básico',
      price: 29.90,
      period: 'mês',
      description: 'Perfeito para pequenos negócios',
      features: [
        'Até 100 produtos',
        'Até 50 pedidos por mês',
        'Suporte por email',
        'Relatórios básicos',
        '1 usuário'
      ],
      popular: false
    },
    {
      id: 'professional',
      name: 'Profissional',
      price: 59.90,
      period: 'mês',
      description: 'Ideal para empresas em crescimento',
      features: [
        'Produtos ilimitados',
        'Pedidos ilimitados',
        'Suporte prioritário',
        'Relatórios avançados',
        'Até 5 usuários',
        'Integração com marketplaces',
        'Backup automático'
      ],
      popular: true
    },
    {
      id: 'enterprise',
      name: 'Empresarial',
      price: 99.90,
      period: 'mês',
      description: 'Para grandes empresas',
      features: [
        'Produtos ilimitados',
        'Pedidos ilimitados',
        'Suporte 24/7',
        'Relatórios personalizados',
        'Usuários ilimitados',
        'Integração com ERPs',
        'Backup automático',
        'API personalizada',
        'Gerente de conta dedicado'
      ],
      popular: false
    }
  ];

  const handleUpgrade = async (planId) => {
    setIsLoading(true);
    // Simular processo de upgrade
    setTimeout(() => {
      setCurrentPlan(planId);
      setIsLoading(false);
      alert('Plano atualizado com sucesso!');
    }, 2000);
  };

  const getStatusColor = (planId) => {
    if (planId === currentPlan) {
      return 'bg-green-100 text-green-800';
    }
    return 'bg-gray-100 text-gray-800';
  };

  const getStatusText = (planId) => {
    if (planId === currentPlan) {
      return 'Plano Atual';
    }
    return 'Upgrade';
  };

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-3xl font-bold text-gray-900">Escolha seu Plano</h1>
          <p className="mt-4 text-lg text-gray-600">
            Selecione o plano que melhor atende às necessidades do seu negócio
          </p>
        </div>

        {/* Current Plan Status */}
        <Card className="bg-primary-50 border-primary-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
                    <CreditCardIcon className="w-6 h-6 text-white" />
                  </div>
                </div>
                <div className="ml-4">
                  <h3 className="text-lg font-semibold text-gray-900">
                    Plano Atual: {plans.find(p => p.id === currentPlan)?.name}
                  </h3>
                  <p className="text-gray-600">
                    R$ {plans.find(p => p.id === currentPlan)?.price}/mês
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <ShieldCheckIcon className="w-5 h-5 text-green-600" />
                <span className="text-sm font-medium text-green-600">Ativo</span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Plans Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 lg:gap-8">
          {plans.map((plan) => (
            <Card 
              key={plan.id} 
              className={`relative ${plan.popular ? 'ring-2 ring-primary-500 shadow-lg' : ''}`}
            >
              {plan.popular && (
                <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                  <span className="bg-primary-600 text-white px-3 py-1 rounded-full text-sm font-medium flex items-center">
                    <StarIcon className="w-4 h-4 mr-1" />
                    Mais Popular
                  </span>
                </div>
              )}
              
              <CardHeader className="text-center pb-4">
                <CardTitle className="text-xl font-bold text-gray-900">
                  {plan.name}
                </CardTitle>
                <div className="mt-4">
                  <span className="text-4xl font-bold text-gray-900">
                    R$ {plan.price}
                  </span>
                  <span className="text-gray-600">/{plan.period}</span>
                </div>
                <p className="text-gray-600 mt-2">{plan.description}</p>
              </CardHeader>

              <CardContent className="pt-0">
                <ul className="space-y-3 mb-6">
                  {plan.features.map((feature, index) => (
                    <li key={index} className="flex items-start">
                      <CheckIcon className="w-5 h-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700">{feature}</span>
                    </li>
                  ))}
                </ul>

                <Button
                  className={`w-full ${
                    plan.id === currentPlan 
                      ? 'bg-gray-400 cursor-not-allowed' 
                      : plan.popular 
                        ? 'bg-primary-600 hover:bg-primary-700' 
                        : 'bg-gray-600 hover:bg-gray-700'
                  }`}
                  disabled={plan.id === currentPlan || isLoading}
                  onClick={() => handleUpgrade(plan.id)}
                >
                  {isLoading ? 'Processando...' : getStatusText(plan.id)}
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Additional Info */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <ShieldCheckIcon className="w-5 h-5 mr-2 text-green-600" />
                Garantia de 30 dias
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-gray-600">
                Teste qualquer plano por 30 dias. Se não ficar satisfeito, 
                devolvemos seu dinheiro sem perguntas.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <CreditCardIcon className="w-5 h-5 mr-2 text-blue-600" />
                Pagamento Seguro
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-gray-600">
                Processamos pagamentos de forma segura através de nossos 
                parceiros certificados. Seus dados estão protegidos.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* FAQ */}
        <Card>
          <CardHeader>
            <CardTitle>Perguntas Frequentes</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">
                Posso mudar de plano a qualquer momento?
              </h4>
              <p className="text-gray-600">
                Sim! Você pode fazer upgrade ou downgrade do seu plano a qualquer momento. 
                As alterações são aplicadas imediatamente.
              </p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">
                O que acontece se eu cancelar minha assinatura?
              </h4>
              <p className="text-gray-600">
                Você mantém acesso ao plano atual até o final do período pago. 
                Após isso, sua conta será convertida para o plano gratuito.
              </p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">
                Há taxas de cancelamento?
              </h4>
              <p className="text-gray-600">
                Não! Você pode cancelar sua assinatura a qualquer momento sem taxas 
                adicionais ou penalidades.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default SubscriptionPage;
