import { useState, useEffect } from 'react'
import { Row, Col, Card, Statistic, Table, Tag, Spin } from 'antd'
import {
  ArrowUpOutlined,
  ArrowDownOutlined,
  MinusOutlined,
  DollarOutlined,
  ShoppingCartOutlined,
  InboxOutlined,
  WarningOutlined,
} from '@ant-design/icons'
import axios from 'axios'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

interface DashboardStats {
  total_sales: number
  total_purchase: number
  total_inventory: number
  anomaly_count: number
  recent_anomalies: any[]
  metrics: Array<{
    metric_name: string
    current_value: number
    previous_value: number
    change_rate: number
    trend: 'up' | 'down' | 'stable'
  }>
}

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardStats()
  }, [])

  const fetchDashboardStats = async () => {
    try {
      const response = await axios.get('/api/v1/inventory/dashboard?days=30')
      setStats(response.data)
    } catch (error) {
      console.error('获取仪表盘数据失败', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', padding: 50 }}><Spin size="large" /></div>
  }

  if (!stats) {
    return <div>暂无数据</div>
  }

  const getTrendIcon = (trend: string) => {
    if (trend === 'up') return <ArrowUpOutlined style={{ color: '#3f8600' }} />
    if (trend === 'down') return <ArrowDownOutlined style={{ color: '#cf1322' }} />
    return <MinusOutlined style={{ color: '#666' }} />
  }

  const getSeverityTag = (severity: string) => {
    const colorMap: any = { high: 'red', medium: 'orange', low: 'blue' }
    const textMap: any = { high: '高', medium: '中', low: '低' }
    return <Tag color={colorMap[severity]}>{textMap[severity]}</Tag>
  }

  const anomalyColumns = [
    {
      title: '异常类型',
      dataIndex: 'anomaly_type',
      key: 'anomaly_type',
    },
    {
      title: '指标',
      dataIndex: 'metric_name',
      key: 'metric_name',
    },
    {
      title: '严重程度',
      dataIndex: 'severity',
      key: 'severity',
      render: (severity: string) => getSeverityTag(severity),
    },
    {
      title: '分析',
      dataIndex: 'ai_analysis',
      key: 'ai_analysis',
      ellipsis: true,
    },
  ]

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="总销售额"
              value={stats.total_sales}
              precision={2}
              prefix={<DollarOutlined />}
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总进货额"
              value={stats.total_purchase}
              precision={2}
              prefix={<ShoppingCartOutlined />}
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总库存额"
              value={stats.total_inventory}
              precision={2}
              prefix={<InboxOutlined />}
              suffix="元"
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="未处理异常"
              value={stats.anomaly_count}
              prefix={<WarningOutlined />}
              valueStyle={{ color: stats.anomaly_count > 0 ? '#cf1322' : '#3f8600' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={24}>
          <Card title="关键指标趋势（近30天）">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={stats.metrics}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="metric_name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="current_value" fill="#1890ff" name="当前周期" />
                <Bar dataKey="previous_value" fill="#d9d9d9" name="上一周期" />
              </BarChart>
            </ResponsiveContainer>
            <Row gutter={16} style={{ marginTop: 16 }}>
              {stats.metrics.map((metric) => (
                <Col span={8} key={metric.metric_name}>
                  <Card size="small">
                    <Statistic
                      title={metric.metric_name}
                      value={metric.change_rate}
                      precision={1}
                      suffix="%"
                      prefix={getTrendIcon(metric.trend)}
                      valueStyle={{
                        color: metric.trend === 'up' ? '#3f8600' : metric.trend === 'down' ? '#cf1322' : '#666',
                      }}
                    />
                  </Card>
                </Col>
              ))}
            </Row>
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={24}>
          <Card title="最近异常告警">
            <Table
              dataSource={stats.recent_anomalies}
              columns={anomalyColumns}
              rowKey="id"
              pagination={false}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
