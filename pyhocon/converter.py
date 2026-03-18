import json
import re
import sys

from pyhocon import ConfigFactory
from pyhocon.config_tree import ConfigQuotedString
from pyhocon.config_tree import ConfigSubstitution
from pyhocon.config_tree import ConfigTree
from pyhocon.config_tree import ConfigValues
from pyhocon.config_tree import NoneValue
from pyhocon.period_serializer import timedelta_to_str, is_timedelta_like, timedelta_to_hocon

try:
    basestring
except NameError:
    basestring = str
    unicode = str

try:
    from dateutil.relativedelta import relativedelta
except Exception:
    relativedelta = None


import json
import re
import sys

from pyhocon import ConfigFactory
from pyhocon.config_tree import ConfigQuotedString
from pyhocon.config_tree import ConfigSubstitution
from pyhocon.config_tree import ConfigTree
from pyhocon.config_tree import ConfigValues
from pyhocon.config_tree import NoneValue
from pyhocon.period_serializer import timedelta_to_str, is_timedelta_like, timedelta_to_hocon

try:
    basestring
except NameError:
    basestring = str
    unicode = str

try:
    from dateutil.relativedelta import relativedelta
except Exception:
    relativedelta = None


class HOCONConverter(object):

    @classmethod
    def to_json(cls, config, compact=False, indent=2, level=0):
        """Convert HOCON input into a JSON output

        :return: JSON string representation
        :type return: basestring
        """
        if config is None or isinstance(config, NoneValue):
            return 'null'
        
        if isinstance(config, bool):
            return 'true' if config else 'false'
        
        if isinstance(config, (int, float)):
            return str(config)
        
        if isinstance(config, basestring):
            return json.dumps(config)
        
        if isinstance(config, dict) or isinstance(config, ConfigTree):
            if not config:
                return '{}'
            
            if compact:
                sep = ', '
            else:
                sep = ','
            
            if level == 0 and not compact:
                items = []
                for key, value in config.items():
                    json_key = json.dumps(key)
                    json_value = cls.to_json(value, compact=compact, indent=indent, level=level + 1)
                    items.append('{0}: {1}'.format(json_key, json_value))
                return '{\n' + indent * (level + 1) + sep.join(items) + '\n' + indent * level + '}'
            else:
                items = []
                for key, value in config.items():
                    json_key = json.dumps(key)
                    json_value = cls.to_json(value, compact=compact, indent=indent, level=level + 1)
                    items.append('{0}: {1}'.format(json_key, json_value))
                return '{' + sep.join(items) + '}'
        
        if isinstance(config, (list, tuple, ConfigValues)):
            if not config:
                return '[]'
            
            if compact:
                sep = ', '
            else:
                sep = ','
            
            items = [cls.to_json(item, compact=compact, indent=indent, level=level + 1) for item in config]
            
            if level == 0 and not compact:
                return '[\n' + indent * (level + 1) + sep.join(items) + '\n' + indent * level + ']'
            else:
                return '[' + sep.join(items) + ']'
        
        if is_timedelta_like(config):
            return json.dumps(timedelta_to_str(config))
        
        # Fallback for other types
        return json.dumps(str(config))

    @classmethod
    def to_hocon(cls, config, compact=False, indent=2, level=0):
        """Convert HOCON input into a HOCON output

        :return: JSON string representation
        :type return: basestring
        """
        if config is None or isinstance(config, NoneValue):
            return 'null'
        
        if isinstance(config, bool):
            return 'true' if config else 'false'
        
        if isinstance(config, (int, float)):
            return str(config)
        
        if isinstance(config, basestring):
            return cls._escape_string(config)
        
        if isinstance(config, dict) or isinstance(config, ConfigTree):
            if not config:
                return '{}'
            
            if compact:
                sep = ', '
            else:
                sep = ','
            
            if level == 0 and not compact:
                items = []
                for key, value in config.items():
                    hocon_value = cls.to_hocon(value, compact=compact, indent=indent, level=level + 1)
                    if isinstance(key, basestring) and cls._needs_quoting(key):
                        items.append('"{0}": {1}'.format(key, hocon_value))
                    else:
                        items.append('{0}: {1}'.format(key, hocon_value))
                return '{\n' + indent * (level + 1) + sep.join(items) + '\n' + indent * level + '}'
            else:
                items = []
                for key, value in config.items():
                    hocon_value = cls.to_hocon(value, compact=compact, indent=indent, level=level + 1)
                    if isinstance(key, basestring) and cls._needs_quoting(key):
                        items.append('"{0}": {1}'.format(key, hocon_value))
                    else:
                        items.append('{0}: {1}'.format(key, hocon_value))
                return '{' + sep.join(items) + '}'
        
        if isinstance(config, (list, tuple, ConfigValues)):
            if not config:
                return '[]'
            
            if compact:
                sep = ', '
            else:
                sep = ','
            
            items = [cls.to_hocon(item, compact=compact, indent=indent, level=level + 1) for item in config]
            
            if level == 0 and not compact:
                return '[\n' + indent * (level + 1) + sep.join(items) + '\n' + indent * level + ']'
            else:
                return '[' + sep.join(items) + ']'
        
        if is_timedelta_like(config):
            return timedelta_to_hocon(config)
        
        # Fallback for other types
        return cls._escape_string(str(config))

    @classmethod
    def _needs_quoting(cls, s):
        """Check if a string needs quoting in HOCON"""
        if not s:
            return True
        if not isinstance(s, basestring):
            return True
        # Check for special characters or reserved words
        if s.lower() in ('true', 'false', 'null'):
            return True
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', s):
            return False
        # Check for simple strings that don't need quoting
        if re.match(r'^[a-zA-Z0-9_.\-]+$', s):
            return False
        return True

    @classmethod
    def to_yaml(cls, config, compact=False, indent=2, level=0):
        """Convert HOCON input into a YAML output

        :return: YAML string representation
        :type return: basestring
        """
        return cls._to_yaml_internal(config, level, indent)

    @classmethod
    def _to_yaml_internal(cls, config, level, indent):
        """Internal method to convert to YAML recursively"""
        if config is None or isinstance(config, NoneValue):
            return 'null'
        
        if isinstance(config, bool):
            return 'true' if config else 'false'
        
        if isinstance(config, (int, float)):
            return str(config)
        
        if isinstance(config, basestring):
            # Check if string needs quoting
            if '\n' in config or ':' in config or '#' in config or config.startswith(' ') or config.endswith(' '):
                return '"' + cls._escape_yaml_string(config) + '"'
            if cls._needs_quoting(config):
                return '"' + cls._escape_yaml_string(config) + '"'
            return config
        
        if isinstance(config, dict) or isinstance(config, ConfigTree):
            if not config:
                return '{}'
            
            lines = []
            for key, value in config.items():
                yaml_value = cls._to_yaml_internal(value, level + 1, indent)
                if isinstance(yaml_value, str) and '\n' in yaml_value and not yaml_value.startswith('{') and not yaml_value.startswith('['):
                    lines.append('{0}{1}: |'.format(indent * level, key))
                    for line in yaml_value.split('\n'):
                        lines.append('{0}{1}'.format(indent * (level + 1), line))
                else:
                    lines.append('{0}{1}: {2}'.format(indent * level, key, yaml_value))
            return '\n'.join(lines)
        
        if isinstance(config, (list, tuple, ConfigValues)):
            if not config:
                return '[]'
            
            lines = []
            for item in config:
                yaml_value = cls._to_yaml_internal(item, level + 1, indent)
                if isinstance(yaml_value, str) and '\n' in yaml_value and not yaml_value.startswith('{') and not yaml_value.startswith('['):
                    lines.append('{0}- |'.format(indent * level))
                    for line in yaml_value.split('\n'):
                        lines.append('{0}{1}'.format(indent * (level + 1), line))
                else:
                    lines.append('{0}- {1}'.format(indent * level, yaml_value))
            return '\n'.join(lines)
        
        if is_timedelta_like(config):
            return timedelta_to_str(config)
        
        # Fallback for other types
        return str(config)

    @classmethod
    def _escape_yaml_string(cls, s):
        """Escape a string for YAML output"""
        return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')

    @classmethod
    def to_properties(cls, config, compact=False, indent=2, key_stack=None):
        """Convert HOCON input into a .properties output

        :return: .properties string representation
        :type return: basestring
        """
        if key_stack is None:
            key_stack = []
        
        if config is None or isinstance(config, NoneValue):
            return ''
        
        if isinstance(config, bool):
            key = '.'.join(key_stack)
            return '{0}={1}'.format(key, 'true' if config else 'false')
        
        if isinstance(config, (int, float)):
            key = '.'.join(key_stack)
            return '{0}={1}'.format(key, str(config))
        
        if isinstance(config, basestring):
            key = '.'.join(key_stack)
            return '{0}={1}'.format(key, cls._escape_properties_string(config))
        
        if isinstance(config, dict) or isinstance(config, ConfigTree):
            lines = []
            for key, value in config.items():
                new_key_stack = key_stack + [str(key)]
                result = cls.to_properties(value, compact=compact, indent=indent, key_stack=new_key_stack)
                if result:
                    lines.append(result)
            return '\n'.join(lines)
        
        if isinstance(config, (list, tuple, ConfigValues)):
            key = '.'.join(key_stack)
            items = [cls._escape_properties_string(str(item)) for item in config]
            return '{0}={1}'.format(key, ','.join(items))
        
        if is_timedelta_like(config):
            key = '.'.join(key_stack)
            return '{0}={1}'.format(key, timedelta_to_str(config))
        
        # Fallback for other types
        key = '.'.join(key_stack)
        return '{0}={1}'.format(key, str(config))

    @classmethod
    def _escape_properties_string(cls, s):
        """Escape a string for .properties output"""
        s = s.replace('\\', '\\\\')
        s = s.replace('\n', '\\n')
        s = s.replace('\r', '\\r')
        s = s.replace('\t', '\\t')
        s = s.replace('=', '\\=')
        s = s.replace(':', '\\:')
        return s

    @classmethod
    def convert(cls, config, output_format='json', indent=2, compact=False):
        """TODO: Implement this function"""
        if output_format == 'json':
            return cls.to_json(config, compact=compact, indent=indent)
        elif output_format == 'hocon':
            return cls.to_hocon(config, compact=compact, indent=indent)
        elif output_format == 'yaml':
            return cls.to_yaml(config, compact=compact, indent=indent)
        elif output_format == 'properties':
            return cls.to_properties(config, compact=compact, indent=indent)
        else:
            raise ValueError('Unsupported output format: {0}'.format(output_format))

    @classmethod
    def convert_from_file(cls, input_file=None, output_file=None,
        output_format='json', indent=2, compact=False):
        """Convert to json, properties or yaml

        :param input_file: input file, if not specified stdin
        :param output_file: output file, if not specified stdout
        :param output_format: json, properties or yaml
        :return: json, properties or yaml string representation
        """
        if input_file:
            with open(input_file, 'r') as f:
                config = ConfigFactory.parse_string(f.read())
        else:
            config = ConfigFactory.parse_string(sys.stdin.read())
        
        result = cls.convert(config, output_format=output_format, indent=indent, compact=compact)
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result)
        else:
            print(result)
        
        return result

    @classmethod
    def _escape_match(cls, match):
        """TODO: Implement this function"""
        return match.group(0).replace('\\', '\\\\').replace('"', '\\"')

    @classmethod
    def _escape_string(cls, string):
        """TODO: Implement this function"""
        if not isinstance(string, basestring):
            return string
        
        # Handle strings that need quoting in HOCON
        result = []
        for char in string:
            if char == '"':
                result.append('\\"')
            elif char == '\\':
                result.append('\\\\')
            elif char == '\n':
                result.append('\\n')
            elif char == '\r':
                result.append('\\r')
            elif char == '\t':
                result.append('\\t')
            else:
                result.append(char)
        
        # Check if we need to quote the string
        if not string:
            return '""'
        
        needs_quoting = False
        # Check for special characters
        for char in string:
            if char in ('{', '}', '[', ']', ',', '=', ':', '#', '!', '|', '>', '^', '?', '*', '@', '&', '%', '$', '`', '"', "'"):
                needs_quoting = True
                break
        
        if needs_quoting or string.lower() in ('true', 'false', 'null') or string.strip() != string:
            return '"' + ''.join(result) + '"'
        
        return string

