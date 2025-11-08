import { useState, useEffect } from 'react'
import { Table, Button, DatePicker, Input, Space, Tag } from 'antd'
import { PlusOutlined, SearchOutlined } from '@ant-design/icons'
import axios from 'axios'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

export default function InventoryList() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState<any>({})

  useEffect(() => {
    fetchData()
  }, [filters])

  const fetchData = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (filters.product_code) params.append('product_code', filters.product_code)
      if (filters.start_date) params.append('start_date', filters.start_date)
      if (filters.end_date) params.append('end_date', filters.end_date)

      const response = await axios.get(`/api/v1/inventory/records?${params.toString()}`)
      setData(response.data)
    } catch (error) {
      console.error('获取数据失败', error)
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    {
      title: '日期',
      dataIndex: 'record_date',
      key: 'record_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '产品代码',
      dataIndex: 'product_code',
      key: 'product_code',
    },
    {
      title: '产品名称',
      dataIndex: 'product_name',
      key: 'product_name',
    },
    {
      title: '类别',
      dataIndex: 'category',
      key: 'category',
      render: (category: string) => category && <Tag>{category}</Tag>,
    },
    {
      title: '进货量',
      dataIndex: 'purchase_quantity',
      key: 'purchase_quantity',
    },
    {
      title: '销售量',
      dataIndex: 'sales_quantity',
      key: 'sales_quantity',
    },
    {
      title: '库存量',
      dataIndex: 'inventory_quantity',
      key: 'inventory_quantity',
    },
    {
      title: '销售额',
      dataIndex: 'sales_amount',
      key: 'sales_amount',
      render: (amount: number) => `¥${amount.toFixed(2)}`,
    },
    {
      title: '数据来源',
      dataIndex: 'data_source',
      key: 'data_source',
      render: (source: string) => <Tag color="blue">{source}</Tag>,
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Space>
          <Input
            placeholder="产品代码"
            prefix={<SearchOutlined />}
            style={{ width: 200 }}
            onChange={(e) => setFilters({ ...filters, product_code: e.target.value })}
          />
          <RangePicker
            onChange={(dates) => {
              setFilters({
                ...filters,
                start_date: dates?.[0]?.toISOString(),
                end_date: dates?.[1]?.toISOString(),
              })
            }}
          />
          <Button type="primary" icon={<PlusOutlined />} disabled>
            新增记录
          </Button>
        </Space>
      </div>
      <Table
        dataSource={data}
        columns={columns}
        rowKey="id"
        loading={loading}
        pagination={{ pageSize: 20 }}
      />
    </div>
  )
}
