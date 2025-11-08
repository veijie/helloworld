"""异常检测服务"""
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app import models
from app.config import get_settings

settings = get_settings()


class AnomalyDetector:
    """异常检测器"""

    def __init__(self, db: Session, tenant_id: int):
        self.db = db
        self.tenant_id = tenant_id

    def detect_anomalies(self, record: models.InventoryRecord) -> List[Dict[str, Any]]:
        """检测单条记录的异常"""
        anomalies = []

        # 获取历史数据用于对比
        historical_data = self._get_historical_data(
            record.product_code,
            record.record_date
        )

        if len(historical_data) < settings.ANOMALY_MIN_DATA_POINTS:
            # 数据点不足，仅进行规则检测
            anomalies.extend(self._rule_based_detection(record))
        else:
            # 进行统计检测
            anomalies.extend(self._statistical_detection(record, historical_data))
            # 进行规则检测
            anomalies.extend(self._rule_based_detection(record))

        return anomalies

    def _get_historical_data(
        self,
        product_code: str,
        before_date: datetime,
        days: int = 30
    ) -> pd.DataFrame:
        """获取历史数据"""
        start_date = before_date - timedelta(days=days)

        records = self.db.query(models.InventoryRecord).filter(
            models.InventoryRecord.tenant_id == self.tenant_id,
            models.InventoryRecord.product_code == product_code,
            models.InventoryRecord.record_date >= start_date,
            models.InventoryRecord.record_date < before_date
        ).all()

        if not records:
            return pd.DataFrame()

        data = [{
            'record_date': r.record_date,
            'purchase_quantity': r.purchase_quantity,
            'sales_quantity': r.sales_quantity,
            'inventory_quantity': r.inventory_quantity,
            'purchase_amount': r.purchase_amount,
            'sales_amount': r.sales_amount,
            'inventory_amount': r.inventory_amount,
        } for r in records]

        return pd.DataFrame(data)

    def _statistical_detection(
        self,
        record: models.InventoryRecord,
        historical_data: pd.DataFrame
    ) -> List[Dict[str, Any]]:
        """基于统计的异常检测"""
        anomalies = []
        metrics = [
            ('purchase_quantity', '进货量'),
            ('sales_quantity', '销售量'),
            ('inventory_quantity', '库存量'),
            ('purchase_amount', '进货金额'),
            ('sales_amount', '销售金额'),
        ]

        for field_name, display_name in metrics:
            current_value = getattr(record, field_name)
            if current_value == 0:
                continue

            historical_values = historical_data[field_name].values
            if len(historical_values) == 0:
                continue

            mean = np.mean(historical_values)
            std = np.std(historical_values)

            if std == 0:
                continue

            z_score = (current_value - mean) / std

            # 检测异常（Z分数超过阈值）
            if abs(z_score) > settings.ANOMALY_Z_SCORE_THRESHOLD:
                severity = self._calculate_severity(abs(z_score))
                deviation = ((current_value - mean) / mean * 100) if mean != 0 else 0

                anomaly = {
                    'anomaly_type': '统计异常',
                    'severity': severity,
                    'metric_name': display_name,
                    'metric_value': current_value,
                    'expected_value': mean,
                    'deviation': deviation,
                    'z_score': z_score,
                    'ai_analysis': self._generate_statistical_analysis(
                        display_name, current_value, mean, z_score
                    ),
                    'suggestions': self._generate_suggestions(
                        field_name, current_value, mean, z_score
                    )
                }
                anomalies.append(anomaly)

        return anomalies

    def _rule_based_detection(
        self,
        record: models.InventoryRecord
    ) -> List[Dict[str, Any]]:
        """基于规则的异常检测"""
        anomalies = []

        # 规则1: 负库存检测
        if record.inventory_quantity < 0:
            anomalies.append({
                'anomaly_type': '业务规则违反',
                'severity': 'high',
                'metric_name': '库存量',
                'metric_value': record.inventory_quantity,
                'expected_value': 0,
                'deviation': None,
                'z_score': None,
                'ai_analysis': f'检测到负库存：{record.inventory_quantity}，这通常表示数据错误或系统bug。',
                'suggestions': ['检查数据录入是否正确', '核对实际库存', '检查系统计算逻辑']
            })

        # 规则2: 销售量大于库存+进货检测
        available = record.inventory_quantity + record.purchase_quantity + record.transfer_in
        if record.sales_quantity > available * 1.1:  # 允许10%容差
            anomalies.append({
                'anomaly_type': '业务规则违反',
                'severity': 'high',
                'metric_name': '销售量',
                'metric_value': record.sales_quantity,
                'expected_value': available,
                'deviation': None,
                'z_score': None,
                'ai_analysis': f'销售量({record.sales_quantity})超过可用库存({available})，可能存在数据错误。',
                'suggestions': ['核对销售记录', '检查库存盘点', '确认是否有未记录的进货']
            })

        # 规则3: 异常价格检测（单价过低或过高）
        if record.sales_quantity > 0 and record.sales_amount > 0:
            unit_price = record.sales_amount / record.sales_quantity
            if unit_price < 0.01:
                anomalies.append({
                    'anomaly_type': '价格异常',
                    'severity': 'medium',
                    'metric_name': '销售单价',
                    'metric_value': unit_price,
                    'expected_value': None,
                    'deviation': None,
                    'z_score': None,
                    'ai_analysis': f'销售单价过低({unit_price:.2f})，可能是价格录入错误或促销活动。',
                    'suggestions': ['确认价格是否正确', '检查是否为促销活动', '核对货币单位']
                })

        # 规则4: 进货量和金额不匹配
        if record.purchase_quantity > 0 and record.purchase_amount == 0:
            anomalies.append({
                'anomaly_type': '数据完整性',
                'severity': 'low',
                'metric_name': '进货金额',
                'metric_value': 0,
                'expected_value': None,
                'deviation': None,
                'z_score': None,
                'ai_analysis': '有进货量但没有进货金额，数据可能不完整。',
                'suggestions': ['补充进货金额信息', '检查数据导入是否完整']
            })

        return anomalies

    def _calculate_severity(self, z_score: float) -> str:
        """计算异常严重程度"""
        if abs(z_score) > 4:
            return 'high'
        elif abs(z_score) > 3:
            return 'medium'
        else:
            return 'low'

    def _generate_statistical_analysis(
        self,
        metric_name: str,
        current: float,
        expected: float,
        z_score: float
    ) -> str:
        """生成统计分析说明"""
        direction = "高于" if current > expected else "低于"
        deviation_pct = abs((current - expected) / expected * 100) if expected != 0 else 0

        return (
            f"{metric_name}为{current:.2f}，{direction}历史平均值{expected:.2f}约{deviation_pct:.1f}%。"
            f"Z分数为{z_score:.2f}，表示该值偏离正常范围较远，需要关注。"
        )

    def _generate_suggestions(
        self,
        field_name: str,
        current: float,
        expected: float,
        z_score: float
    ) -> List[str]:
        """生成改进建议"""
        suggestions = []

        if 'sales' in field_name:
            if current > expected:
                suggestions = [
                    '检查是否有大批量订单',
                    '确认是否为促销活动导致',
                    '核对库存是否充足',
                    '分析销售渠道变化'
                ]
            else:
                suggestions = [
                    '检查是否有市场变化',
                    '分析竞品情况',
                    '考虑促销策略',
                    '检查产品是否缺货'
                ]
        elif 'purchase' in field_name:
            if current > expected:
                suggestions = [
                    '确认是否为补货策略调整',
                    '检查是否有大型活动备货',
                    '核对采购订单',
                    '评估库存周转率'
                ]
            else:
                suggestions = [
                    '检查供应链是否正常',
                    '确认库存水平是否合理',
                    '评估采购计划'
                ]
        elif 'inventory' in field_name:
            if current > expected:
                suggestions = [
                    '检查是否存在积压',
                    '考虑促销清理库存',
                    '评估采购计划',
                    '分析销售趋势'
                ]
            else:
                suggestions = [
                    '检查是否需要补货',
                    '确认是否影响销售',
                    '评估安全库存水平'
                ]

        return suggestions


async def analyze_with_ai(anomaly_data: Dict[str, Any], api_key: str) -> Optional[str]:
    """使用Claude AI进行深度分析（可选）"""
    if not api_key:
        return None

    try:
        from anthropic import Anthropic

        client = Anthropic(api_key=api_key)

        prompt = f"""作为一个专业的BI数据分析师，请分析以下异常情况：

异常类型: {anomaly_data.get('anomaly_type')}
指标名称: {anomaly_data.get('metric_name')}
当前值: {anomaly_data.get('metric_value')}
期望值: {anomaly_data.get('expected_value')}
偏差: {anomaly_data.get('deviation')}%

请提供：
1. 可能的原因分析
2. 具体的改进建议
3. 潜在的风险提示

请用中文回答，简洁明了。"""

        message = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text
    except Exception as e:
        print(f"AI分析失败: {str(e)}")
        return None
