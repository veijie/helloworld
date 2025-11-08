import { useState } from 'react'
import { Upload, Button, Card, Alert, Progress, Result, message, Typography } from 'antd'
import { InboxOutlined, DownloadOutlined } from '@ant-design/icons'
import axios from 'axios'

const { Dragger } = Upload
const { Paragraph, Text } = Typography

export default function DataImport() {
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<any>(null)

  const handleUpload = async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)

    setUploading(true)
    setResult(null)

    try {
      const response = await axios.post('/api/v1/inventory/import', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      setResult(response.data)
      message.success('导入完成！')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '导入失败')
    } finally {
      setUploading(false)
    }

    return false
  }

  const downloadTemplate = () => {
    // 创建示例CSV模板
    const template = `record_date,product_code,product_name,category,purchase_quantity,purchase_amount,sales_quantity,sales_amount,transfer_in,transfer_out,inventory_quantity,inventory_amount,notes
2024-01-01,P001,产品A,电子产品,100,50000,80,64000,0,0,20,10000,
2024-01-02,P001,产品A,电子产品,50,25000,90,72000,0,0,30,15000,
2024-01-03,P002,产品B,日用品,200,20000,150,30000,0,0,50,5000,`

    const blob = new Blob([template], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '导入模板.csv'
    link.click()
  }

  return (
    <div>
      <Alert
        message="数据导入说明"
        description={
          <div>
            <Paragraph>
              1. 支持Excel (.xlsx, .xls) 和 CSV (.csv) 格式文件
            </Paragraph>
            <Paragraph>
              2. 必填字段：record_date（日期）、product_code（产品代码）、product_name（产品名称）
            </Paragraph>
            <Paragraph>
              3. 可选字段：category（类别）、purchase_quantity（进货量）、purchase_amount（进货金额）、
              sales_quantity（销售量）、sales_amount（销售金额）、transfer_in（调入）、transfer_out（调出）、
              inventory_quantity（库存量）、inventory_amount（库存金额）、notes（备注）
            </Paragraph>
            <Paragraph>
              4. 系统将自动检测数据异常并生成分析报告
            </Paragraph>
          </div>
        }
        type="info"
        style={{ marginBottom: 24 }}
        action={
          <Button icon={<DownloadOutlined />} onClick={downloadTemplate}>
            下载模板
          </Button>
        }
      />

      <Card>
        <Dragger
          name="file"
          accept=".xlsx,.xls,.csv"
          beforeUpload={handleUpload}
          showUploadList={false}
          disabled={uploading}
        >
          <p className="ant-upload-drag-icon">
            <InboxOutlined />
          </p>
          <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
          <p className="ant-upload-hint">
            支持 Excel 和 CSV 格式，单次上传
          </p>
        </Dragger>

        {uploading && (
          <div style={{ marginTop: 24 }}>
            <Progress percent={100} status="active" />
            <div style={{ textAlign: 'center', marginTop: 8 }}>
              正在导入数据，请稍候...
            </div>
          </div>
        )}

        {result && (
          <Result
            status={result.failed === 0 ? 'success' : 'warning'}
            title="导入完成"
            subTitle={
              <div>
                <Paragraph>
                  <Text strong>总记录数：</Text>{result.total_records}
                </Paragraph>
                <Paragraph>
                  <Text strong style={{ color: '#52c41a' }}>成功导入：</Text>{result.successful}
                </Paragraph>
                {result.failed > 0 && (
                  <Paragraph>
                    <Text strong style={{ color: '#ff4d4f' }}>导入失败：</Text>{result.failed}
                  </Paragraph>
                )}
                {result.anomalies_detected > 0 && (
                  <Paragraph>
                    <Text strong style={{ color: '#faad14' }}>检测到异常：</Text>{result.anomalies_detected}
                  </Paragraph>
                )}
              </div>
            }
            extra={[
              <Button type="primary" key="view" href="#/anomalies">
                查看异常
              </Button>,
              <Button key="continue" onClick={() => setResult(null)}>
                继续导入
              </Button>,
            ]}
          />
        )}
      </Card>
    </div>
  )
}
