import { useState, useEffect } from 'react'
import { Table, Tag, Select, Card, Descriptions, Space } from 'antd'
import axios from 'axios'
import dayjs from 'dayjs'

const { Option } = Select

export default function AnomalyList() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)
  const [severity, setSeverity] = useState<string>()

  useEffect(() => {
    fetchData()
  }, [severity])

  const fetchData = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (severity) params.append('severity', severity)
      params.append('is_resolved', 'false')

      const response = await axios.get(`/api/v1/inventory/anomalies?${params.toString()}`)
      setData(response.data)
    } catch (error) {
      console.error('获取异常数据失败', error)
    } finally {
      setLoading(false)
    }
  }

  const getSeverityTag = (severity: string) => {
    const colorMap: any = { high: 'red', medium: 'orange', low: 'blue' }
    const textMap: any = { high: '高', medium: '中', low: '低' }
    return <Tag color={colorMap[severity]}>{textMap[severity]}</Tag>
  }

  const columns = [
    {
      title: '检测时间',
      dataIndex: 'detected_at',
      key: 'detected_at',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '异常类型',
      dataIndex: 'anomaly_type',
      key: 'anomaly_type',
    },
    {
      title: '严重程度',
      dataIndex: 'severity',
      key: 'severity',
      render: (severity: string) => getSeverityTag(severity),
    },
    {
      title: '指标名称',
      dataIndex: 'metric_name',
      key: 'metric_name',
    },
    {
      title: '当前值',
      dataIndex: 'metric_value',
      key: 'metric_value',
      render: (value: number) => value?.toFixed(2),
    },
    {
      title: '期望值',
      dataIndex: 'expected_value',
      key: 'expected_value',
      render: (value: number) => value?.toFixed(2),
    },
    {
      title: 'Z分数',
      dataIndex: 'z_score',
      key: 'z_score',
      render: (value: number) => value?.toFixed(2),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Space>
          <span>严重程度:</span>
          <Select
            style={{ width: 120 }}
            placeholder="全部"
            allowClear
            onChange={setSeverity}
          >
            <Option value="high">高</Option>
            <Option value="medium">中</Option>
            <Option value="low">低</Option>
          </Select>
        </Space>
      </div>
      <Table
        dataSource={data}
        columns={columns}
        rowKey="id"
        loading={loading}
        expandable={{
          expandedRowRender: (record: any) => (
            <Card>
              <Descriptions title="详细分析" column={1} bordered>
                <Descriptions.Item label="AI分析">
                  {record.ai_analysis}
                </Descriptions.Item>
                <Descriptions.Item label="改进建议">
                  {record.suggestions && (
                    <ul style={{ margin: 0, paddingLeft: 20 }}>
                      {record.suggestions.map((suggestion: string, index: number) => (
                        <li key={index}>{suggestion}</li>
                      ))}
                    </ul>
                  )}
                </Descriptions.Item>
              </Descriptions>
            </Card>
          ),
        }}
      />
    </div>
  )
}
