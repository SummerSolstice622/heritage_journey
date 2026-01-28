"""
Test cases for heritage models
"""
import pytest
from datetime import date


class TestWorldHeritageModel:
    """Test cases for WorldHeritage model"""

    def test_model_initialization(self):
        """Test model can be initialized with default values"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            name_en='Test Site',
            name_zh='测试站点',
            country_en='China',
            country_zh='中国',
            category='C'
        )

        assert heritage.unique_number == 1
        assert heritage.name_en == 'Test Site'
        assert heritage.name_zh == '测试站点'
        assert heritage.country_en == 'China'
        assert heritage.country_zh == '中国'
        assert heritage.category == 'C'
        # Default values
        assert heritage.short_description_en == ''
        assert heritage.short_description_zh == ''
        assert heritage.date_inscribed == 0
        assert heritage.danger == 0
        assert heritage.transboundary == 0

    def test_name_property_prefers_chinese(self):
        """Test name property returns Chinese when available"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            name_en='Great Wall',
            name_zh='长城'
        )

        assert heritage.name == '长城'

    def test_name_property_fallback_to_english(self):
        """Test name property returns English when Chinese not available"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            name_en='Great Wall',
            name_zh=''
        )

        assert heritage.name == 'Great Wall'

    def test_country_property_prefers_chinese(self):
        """Test country property returns Chinese when available"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            country_en='China',
            country_zh='中国'
        )

        assert heritage.country == '中国'

    def test_country_property_fallback_to_english(self):
        """Test country property returns English when Chinese not available"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            country_en='China',
            country_zh=''
        )

        assert heritage.country == 'China'

    def test_countries_property_single_country(self):
        """Test countries property returns list with single country"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            country_zh='中国'
        )

        assert heritage.countries == ['中国']

    def test_countries_property_multiple_countries(self):
        """Test countries property handles transboundary sites"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            country_zh='中国, 日本, 韩国'
        )

        assert heritage.countries == ['中国', '日本', '韩国']

    def test_countries_property_handles_empty(self):
        """Test countries property handles empty country"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            country_zh=''
        )

        assert heritage.countries == []

    def test_is_transboundary_property(self):
        """Test is_transboundary property"""
        from backend.heritage.models import WorldHeritage

        heritage_normal = WorldHeritage(
            unique_number=1,
            transboundary=0
        )
        heritage_trans = WorldHeritage(
            unique_number=1,
            transboundary=1
        )

        assert heritage_normal.is_transboundary is False
        assert heritage_trans.is_transboundary is True

    def test_category_name_property(self):
        """Test category_name property"""
        from backend.heritage.models import WorldHeritage

        heritage_cultural = WorldHeritage(unique_number=1, category='C')
        heritage_natural = WorldHeritage(unique_number=1, category='N')
        heritage_mixed = WorldHeritage(unique_number=1, category='M')
        heritage_unknown = WorldHeritage(unique_number=1, category='X')

        assert heritage_cultural.category_name == '文化遗产'
        assert heritage_natural.category_name == '自然遗产'
        assert heritage_mixed.category_name == '混合遗产'
        assert heritage_unknown.category_name == ''

    def test_to_dict_contains_all_fields(self):
        """Test to_dict method contains all required fields"""
        from backend.heritage.models import WorldHeritage

        heritage = WorldHeritage(
            unique_number=1,
            name_en='Test',
            name_zh='测试',
            short_description_en='Desc',
            short_description_zh='描述',
            country_en='China',
            country_zh='中国',
            category='C',
            date_inscribed=2000,
            longitude=100.0,
            latitude=30.0,
            area_hectares=100.0,
            criteria_txt='criteria',
            danger=0,
            transboundary=0,
            secondary_dates='2020',
            date_end=None,
            danger_list=''
        )

        data = heritage.to_dict()

        assert 'unique_number' in data
        assert 'name_en' in data
        assert 'name_zh' in data
        assert 'short_description_en' in data
        assert 'short_description_zh' in data
        assert 'country_en' in data
        assert 'country_zh' in data
        assert 'category' in data
        assert 'date_inscribed' in data
        assert 'longitude' in data
        assert 'latitude' in data
        assert 'area_hectares' in data
        assert 'criteria_txt' in data
        assert 'danger' in data
        assert 'transboundary' in data
        assert 'secondary_dates' in data
        assert 'date_end' in data
        assert 'danger_list' in data

    def test_from_dict_creates_instance(self):
        """Test from_dict class method creates instance correctly"""
        from backend.heritage.models import WorldHeritage

        data = {
            'unique_number': 123,
            'name_en': 'Test Site',
            'name_zh': '测试站点',
            'short_description_en': 'Description',
            'short_description_zh': '描述',
            'country_en': 'China',
            'country_zh': '中国',
            'category': 'C',
            'date_inscribed': 2020,
            'longitude': 100.0,
            'latitude': 30.0,
            'area_hectares': 500.0,
            'criteria_txt': 'cultural',
            'danger': 0,
            'transboundary': 0,
            'secondary_dates': '',
            'date_end': None,
            'danger_list': ''
        }

        heritage = WorldHeritage.from_dict(data)

        assert heritage.unique_number == 123
        assert heritage.name_en == 'Test Site'
        assert heritage.name_zh == '测试站点'
        assert heritage.category == 'C'

    def test_safe_int_conversion(self):
        """Test _safe_int handles various inputs"""
        from backend.heritage.models import WorldHeritage

        assert WorldHeritage._safe_int('2023') == 2023
        assert WorldHeritage._safe_int('2023.0') == 2023
        assert WorldHeritage._safe_int(2023.5) == 2023
        assert WorldHeritage._safe_int(None) == 0
        assert WorldHeritage._safe_int('invalid') == 0

    def test_safe_float_conversion(self):
        """Test _safe_float handles various inputs"""
        from backend.heritage.models import WorldHeritage

        assert WorldHeritage._safe_float('100.5') == 100.5
        assert WorldHeritage._safe_float(100.5) == 100.5
        assert WorldHeritage._safe_float(None) == 0.0
        assert WorldHeritage._safe_float('invalid') == 0.0

    def test_strip_html_tags(self):
        """Test _strip_html_tags removes HTML tags"""
        from backend.heritage.models import WorldHeritage

        text = '<p>Hello</p> <em>World</em>'
        result = WorldHeritage._strip_html_tags(text)
        assert result == 'Hello World'

        # Test with None
        assert WorldHeritage._strip_html_tags(None) is None

        # Test with plain text
        assert WorldHeritage._strip_html_tags('No tags') == 'No tags'


class TestHeritageVisitModel:
    """Test cases for HeritageVisit model"""

    def test_heritage_visit_initialization(self):
        """Test HeritageVisit can be initialized"""
        from backend.heritage.models import HeritageVisit

        visit = HeritageVisit(
            unique_number=1,
            visit_date='2024-01-15'
        )

        assert visit.unique_number == 1
        assert visit.visit_date == '2024-01-15'

    def test_heritage_visit_with_heritage(self):
        """Test HeritageVisit with associated heritage"""
        from backend.heritage.models import HeritageVisit, WorldHeritage

        heritage = WorldHeritage(unique_number=1, name_zh='长城')
        visit = HeritageVisit(
            unique_number=1,
            visit_date='2024-01-15',
            heritage=heritage
        )

        assert visit.heritage is not None
        assert visit.heritage.name_zh == '长城'
