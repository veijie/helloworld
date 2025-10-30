"""
农历转换工具
使用 lunarcalendar 库进行农历和阳历之间的转换
"""
from lunarcalendar import Converter, Lunar, Solar
from datetime import date


class LunarCalendarUtil:
    """农历日历工具类"""

    @staticmethod
    def lunar_to_solar(year, month, day, is_leap=False):
        """
        农历转阳历

        Args:
            year: 农历年份
            month: 农历月份 (1-12)
            day: 农历日期 (1-30)
            is_leap: 是否闰月

        Returns:
            tuple: (solar_year, solar_month, solar_day, is_adjusted, note)
        """
        try:
            # 检查月底调整
            lunar = Lunar(year, month, day, isleap=is_leap)

            # 获取该月的实际天数
            max_day = LunarCalendarUtil.get_lunar_month_days(year, month, is_leap)

            is_adjusted = False
            adjustment_note = None

            # 如果指定的日期超过该月最大天数，调整到最后一天
            if day > max_day:
                is_adjusted = True
                adjustment_note = f"原农历{month}月{day}日超过该月天数({max_day}天)，已调整到{month}月{max_day}日"
                lunar = Lunar(year, month, max_day, isleap=is_leap)

            # 转换为阳历
            solar = Converter.Lunar2Solar(lunar)

            return solar.year, solar.month, solar.day, is_adjusted, adjustment_note

        except Exception as e:
            raise ValueError(f"农历转换失败: {str(e)}")

    @staticmethod
    def solar_to_lunar(year, month, day):
        """
        阳历转农历

        Args:
            year: 阳历年份
            month: 阳历月份 (1-12)
            day: 阳历日期 (1-31)

        Returns:
            tuple: (lunar_year, lunar_month, lunar_day, is_leap)
        """
        try:
            solar = Solar(year, month, day)
            lunar = Converter.Solar2Lunar(solar)
            return lunar.year, lunar.month, lunar.day, lunar.isleap
        except Exception as e:
            raise ValueError(f"阳历转农历失败: {str(e)}")

    @staticmethod
    def get_lunar_month_days(year, month, is_leap=False):
        """
        获取指定农历月份的天数

        Args:
            year: 农历年份
            month: 农历月份
            is_leap: 是否闰月

        Returns:
            int: 该月的天数
        """
        try:
            # 尝试创建该月的最后一天 (通常是29或30)
            for day in [30, 29]:
                try:
                    lunar = Lunar(year, month, day, isleap=is_leap)
                    # 如果能创建，说明该月至少有这么多天
                    return day
                except:
                    continue
            return 29  # 默认29天
        except:
            return 29

    @staticmethod
    def generate_yearly_birthday(birthday, year):
        """
        为指定年份生成生日日期

        Args:
            birthday: Birthday 对象
            year: 年份

        Returns:
            dict: {
                'year': int,
                'calculated_month': int,
                'calculated_day': int,
                'original_lunar_month': int or None,
                'original_lunar_day': int or None,
                'is_adjusted': bool,
                'adjustment_note': str or None
            }
        """
        if birthday.birthday_type == 'lunar':
            # 农历生日
            solar_year, solar_month, solar_day, is_adjusted, note = \
                LunarCalendarUtil.lunar_to_solar(
                    year,
                    birthday.lunar_month,
                    birthday.lunar_day,
                    is_leap=False
                )

            return {
                'year': year,
                'calculated_month': solar_month,
                'calculated_day': solar_day,
                'original_lunar_month': birthday.lunar_month,
                'original_lunar_day': birthday.lunar_day,
                'is_adjusted': is_adjusted,
                'adjustment_note': note
            }
        else:
            # 阳历生日
            return {
                'year': year,
                'calculated_month': birthday.solar_month,
                'calculated_day': birthday.solar_day,
                'original_lunar_month': None,
                'original_lunar_day': None,
                'is_adjusted': False,
                'adjustment_note': None
            }

    @staticmethod
    def batch_generate_yearly_birthdays(birthday, start_year=2025, end_year=2076):
        """
        批量生成多年的生日日期

        Args:
            birthday: Birthday 对象
            start_year: 起始年份
            end_year: 结束年份

        Returns:
            list: 包含多个年度生日信息的列表
        """
        yearly_birthdays = []

        for year in range(start_year, end_year + 1):
            try:
                yearly_data = LunarCalendarUtil.generate_yearly_birthday(birthday, year)
                yearly_birthdays.append(yearly_data)
            except Exception as e:
                # 记录错误但继续处理其他年份
                print(f"生成 {year} 年生日失败: {str(e)}")
                continue

        return yearly_birthdays
