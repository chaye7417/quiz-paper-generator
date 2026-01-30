"""
应用样式定义模块

定义 macOS 风格的颜色、字体和样式常量。
使用 CustomTkinter 的颜色元组格式支持 Dark/Light 模式自动切换。
"""

import customtkinter as ctk
from typing import Dict, Tuple, Union
import platform


# 颜色类型：可以是单个颜色字符串，或 (light, dark) 元组
ColorType = Union[str, Tuple[str, str]]


class AppStyles:
    """
    应用样式类
    
    提供 macOS 原生风格的颜色、字体和间距定义。
    使用 CTk 颜色元组格式自动支持 Dark/Light 模式切换。
    """
    
    # ==================== 颜色定义（使用元组格式：light, dark）====================
    
    COLORS: Dict[str, ColorType] = {
        # 背景色
        'background': ('#F5F5F7', '#1C1C1E'),
        'background_secondary': ('#FFFFFF', '#2C2C2E'),
        'surface': ('#FFFFFF', '#2C2C2E'),
        
        # 文本颜色
        'text_primary': ('#1D1D1F', '#FFFFFF'),
        'text_secondary': ('#86868B', '#98989D'),
        'text_tertiary': ('#AEAEB2', '#636366'),
        
        # 边框颜色
        'border': ('#E5E5EA', '#38383A'),
        'border_light': ('#F2F2F7', '#48484A'),
        
        # 强调色
        'accent': ('#007AFF', '#0A84FF'),
        'accent_hover': ('#0051A8', '#409CFF'),
        
        # 状态颜色
        'success': ('#34C759', '#30D158'),
        'warning': ('#FF9500', '#FF9F0A'),
        'error': ('#FF3B30', '#FF453A'),
        
        # 侧边栏
        'sidebar': ('#F5F5F7', '#2C2C2E'),
        'sidebar_selected': ('#E8E8ED', '#3A3A3C'),
    }
    
    # ==================== 字体定义 ====================
    
    @staticmethod
    def get_font_family() -> str:
        """获取系统适用的字体族"""
        system = platform.system()
        if system == 'Darwin':  # macOS
            return 'SF Pro Text'
        elif system == 'Windows':
            return 'Segoe UI'
        else:
            return 'Ubuntu'
    
    @staticmethod
    def get_display_font() -> str:
        """获取显示用字体族"""
        system = platform.system()
        if system == 'Darwin':
            return 'SF Pro Display'
        elif system == 'Windows':
            return 'Segoe UI'
        else:
            return 'Ubuntu'
    
    @staticmethod
    def get_mono_font() -> str:
        """获取等宽字体族"""
        system = platform.system()
        if system == 'Darwin':
            return 'SF Mono'
        elif system == 'Windows':
            return 'Consolas'
        else:
            return 'Ubuntu Mono'
    
    # 字体大小
    FONT_SIZES = {
        'title': 24,
        'heading': 17,
        'subheading': 15,
        'body': 13,
        'caption': 11,
        'small': 10,
    }
    
    # ==================== 间距定义 ====================
    
    SPACING = {
        'xs': 4,
        'sm': 8,
        'md': 12,
        'lg': 16,
        'xl': 24,
        'xxl': 32,
    }
    
    # ==================== 圆角定义 ====================
    
    CORNER_RADIUS = {
        'sm': 6,
        'md': 10,
        'lg': 14,
        'xl': 20,
    }
    
    def __init__(self):
        """初始化样式"""
        pass
    
    def get_color(self, name: str) -> ColorType:
        """
        获取指定名称的颜色
        
        返回颜色元组 (light, dark)，CTk 会自动根据当前主题选择
        """
        return self.COLORS.get(name, ('#000000', '#FFFFFF'))
    
    def get_font(self, style: str = 'body', weight: str = 'normal') -> Tuple[str, int, str]:
        """
        获取字体配置元组
        
        Args:
            style: 字体样式 ('title', 'heading', 'body', 'caption')
            weight: 字体粗细 ('normal', 'bold')
            
        Returns:
            (font_family, size, weight) 元组
        """
        if style in ('title', 'heading'):
            family = self.get_display_font()
        elif style == 'mono':
            family = self.get_mono_font()
        else:
            family = self.get_font_family()
        
        size = self.FONT_SIZES.get(style, self.FONT_SIZES['body'])
        return (family, size, weight)
    
    @staticmethod
    def configure_ctk():
        """
        配置 CustomTkinter 的全局设置
        
        应在应用启动时调用
        """
        # 设置默认外观模式为跟随系统
        ctk.set_appearance_mode('system')
        
        # 设置默认颜色主题
        ctk.set_default_color_theme('blue')
    
    @staticmethod
    def set_appearance_mode(mode: str):
        """
        设置外观模式
        
        Args:
            mode: 'Light', 'Dark', 或 'System'
        """
        ctk.set_appearance_mode(mode)
    
    @staticmethod
    def get_appearance_mode() -> str:
        """获取当前外观模式"""
        return ctk.get_appearance_mode()
    
    # ==================== 组件样式配置 ====================
    
    def get_button_config(self, style: str = 'primary') -> Dict:
        """
        获取按钮配置
        
        Args:
            style: 按钮样式 ('primary', 'secondary', 'text')
            
        Note:
            不包含 height 和 font 属性，由调用者根据需要单独指定
        """
        base_config = {
            'corner_radius': self.CORNER_RADIUS['md'],
        }
        
        if style == 'primary':
            return {
                **base_config,
                'fg_color': self.get_color('accent'),
                'hover_color': self.get_color('accent_hover'),
                'text_color': '#FFFFFF',
            }
        elif style == 'secondary':
            return {
                **base_config,
                'fg_color': 'transparent',
                'hover_color': self.get_color('border'),
                'text_color': self.get_color('text_primary'),
                'border_width': 1,
                'border_color': self.get_color('border'),
            }
        else:  # text
            return {
                **base_config,
                'fg_color': 'transparent',
                'hover_color': self.get_color('border_light'),
                'text_color': self.get_color('accent'),
            }
    
    def get_entry_config(self) -> Dict:
        """获取输入框配置"""
        return {
            'corner_radius': self.CORNER_RADIUS['sm'],
            'border_width': 1,
            'border_color': self.get_color('border'),
            'fg_color': self.get_color('surface'),
            'text_color': self.get_color('text_primary'),
            'placeholder_text_color': self.get_color('text_tertiary'),
            'font': self.get_font('body'),
            'height': 36,
        }
    
    def get_label_config(self, style: str = 'body') -> Dict:
        """获取标签配置"""
        return {
            'font': self.get_font(style),
            'text_color': self.get_color('text_primary'),
        }
    
    def get_frame_config(self, style: str = 'default') -> Dict:
        """获取框架配置"""
        if style == 'card':
            return {
                'corner_radius': self.CORNER_RADIUS['lg'],
                'fg_color': self.get_color('surface'),
                'border_width': 1,
                'border_color': self.get_color('border'),
            }
        elif style == 'sidebar':
            return {
                'corner_radius': 0,
                'fg_color': self.get_color('sidebar'),
            }
        else:
            return {
                'corner_radius': 0,
                'fg_color': 'transparent',
            }
    
    def get_checkbox_config(self) -> Dict:
        """获取复选框配置"""
        return {
            'corner_radius': self.CORNER_RADIUS['sm'],
            'border_width': 2,
            'fg_color': self.get_color('accent'),
            'hover_color': self.get_color('accent_hover'),
            'border_color': self.get_color('border'),
            'checkmark_color': '#FFFFFF',
            'text_color': self.get_color('text_primary'),
            'font': self.get_font('body'),
        }
    
    def get_switch_config(self) -> Dict:
        """获取开关配置"""
        return {
            'corner_radius': 10,
            'button_color': '#FFFFFF',
            'fg_color': self.get_color('border'),
            'progress_color': self.get_color('accent'),
            'font': self.get_font('body'),
            'text_color': self.get_color('text_primary'),
        }
    
    def get_slider_config(self) -> Dict:
        """获取滑块配置"""
        return {
            'corner_radius': 10,
            'button_corner_radius': 10,
            'fg_color': self.get_color('border'),
            'progress_color': self.get_color('accent'),
            'button_color': '#FFFFFF',
            'button_hover_color': ('#F0F0F0', '#3A3A3C'),
        }
    
    def get_progressbar_config(self) -> Dict:
        """获取进度条配置"""
        return {
            'corner_radius': 6,
            'fg_color': self.get_color('border'),
            'progress_color': self.get_color('accent'),
            'height': 8,
        }
    
    def get_textbox_config(self) -> Dict:
        """获取文本框配置"""
        return {
            'corner_radius': self.CORNER_RADIUS['md'],
            'border_width': 1,
            'border_color': self.get_color('border'),
            'fg_color': self.get_color('surface'),
            'text_color': self.get_color('text_primary'),
            'font': self.get_font('mono'),
        }
    
    def get_optionmenu_config(self) -> Dict:
        """获取下拉菜单配置"""
        return {
            'corner_radius': self.CORNER_RADIUS['sm'],
            'fg_color': self.get_color('surface'),
            'button_color': self.get_color('border'),
            'button_hover_color': self.get_color('accent'),
            'text_color': self.get_color('text_primary'),
            'font': self.get_font('body'),
            'dropdown_fg_color': self.get_color('surface'),
            'dropdown_hover_color': self.get_color('border'),
            'dropdown_text_color': self.get_color('text_primary'),
        }


# 全局样式实例
styles = AppStyles()
