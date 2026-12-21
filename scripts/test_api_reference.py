#!/usr/bin/env python
# coding: utf-8
"""Unit tests for scripts/api_reference.py.

Usage:
  python scripts/test_api_reference.py
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import api_reference  # noqa: E402

_XMLNS = 'www.iec.ch/public/TC65SC65BWG7TF10'
_HEAD = ('<?xml version="1.0" encoding="utf-8"?>\n<Project xmlns="{}" '
         'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><Types><GlobalNamespace>\n').format(_XMLNS)
_TAIL = '</GlobalNamespace></Types></Project>\n'


def _var(name, order, type_xml, doc='', default=''):
    init = '<InitialValue><SimpleValue value="{}" /></InitialValue>'.format(default) if default else ''
    doc_xml = '<Documentation xsi:type="SimpleText">{}</Documentation>'.format(doc) if doc else ''
    return '<Variable name="{}" orderWithinParamSet="{}">{}<Type>{}</Type>{}</Variable>'.format(
        name, order, doc_xml, type_xml, init)


def _simple(name):
    return '<TypeName>{}</TypeName>'.format(name)


_OPEN_ARRAY = ('<InstantlyDefinedType xsi:type="ArrayTypeSpec"><BaseType><TypeName>lreal</TypeName></BaseType>'
               '<DimensionSpec dimensionNumber="1"><VariableLength>true</VariableLength></DimensionSpec>'
               '</InstantlyDefinedType>')
_FIXED_ARRAY = ('<InstantlyDefinedType xsi:type="ArrayTypeSpec"><BaseType><TypeName>dint</TypeName></BaseType>'
                '<DimensionSpec dimensionNumber="1"><IndexRange lower="0" upper="7" /></DimensionSpec>'
                '<DimensionSpec dimensionNumber="2"><IndexRange lower="1" upper="3" /></DimensionSpec>'
                '</InstantlyDefinedType>')


def _function(name, doc, groups, result='lreal', tag='Function'):
    """groups: [(element name, variable XML)] in the order of the XML."""
    params = ''.join('<{0}>{1}</{0}>'.format(g, v) for g, v in groups)
    result_xml = '<ResultType><TypeName>{}</TypeName></ResultType>'.format(result) if result else ''
    return ('<{0} name="{1}"><Documentation xsi:type="SimpleText">{2}</Documentation>{3}'
            '<Parameters>{4}</Parameters></{0}>\n').format(tag, name, doc, result_xml, params)


def _struct(name, doc, members):
    body = ''.join('<Member name="{}"><Documentation xsi:type="SimpleText">{}</Documentation>'
                   '<Type>{}</Type></Member>'.format(n, d, t) for n, t, d in members)
    return ('<DataTypeDecl name="{}"><Documentation xsi:type="SimpleText">{}</Documentation>'
            '<UserDefinedTypeSpec xsi:type="StructTypeSpec">{}</UserDefinedTypeSpec></DataTypeDecl>\n'
            ).format(name, doc, body)


_EN = ('InputVars', _var('en', 1, _simple('bool')))
_ENO = ('OutputVars', _var('eno', 2, _simple('bool')))

_ALPHA_SCALE = _function(
    'Alpha_scale',
    'Scale a value. scale(2.0, 3.0) = 6.0. Use it for a gain. '
    '@input input_value The value (a &lt; b). @inout table The table. '
    '@output used_count The number used. @return The scaled value. @error If gain is 0. @error If table is empty.',
    [_EN, _ENO,
     ('InputVars', _var('input_value', 3, _simple('lreal'), 'The value.')),
     ('InoutVars', _var('table', 4, _OPEN_ARRAY, 'The table.')),
     ('InputVars', _var('gain', 5, _simple('lreal'), 'The gain. Default: 1.0.', '1.0')),
     ('OutputVars', _var('used_count', 6, _simple('dint'), 'The number used.'))])
_ALPHA_PRIVATE = _function('private_Alpha_help', 'Internal.', [_EN, _ENO], result='bool')
_SYS_QUOTE = _function('jiec_quote', 'Quote a text.', [_EN, _ENO], result='string[1986]')
_ALPHA_T = _struct('Alpha_t', 'The state of alpha. It holds a grid.',
                   [('grid_values', _FIXED_ARRAY, 'The grid a|b.'), ('used_count', _simple('dint'), 'The count.')])
_BETA_BLOCK = _function('Beta_filter', 'A filter.', [_ENO, ('InputVars', _var('reset', 1, _simple('bool'), 'Reset.'))],
                        result='', tag='FunctionBlock')
_STACK = (_struct('Stack_dint_t', 'A stack.', [('used_count', _simple('dint'), 'The count.')])
          + _function('Stack_dint_push', 'Push one element. @inout self The stack. @return true on success.',
                      [_EN, _ENO, ('InoutVars', _var('self', 3, _simple('Stack_dint_t')))], result='bool')
          + _function('Stack_job_push', 'Push one element. @inout self The stack. @return true on success.',
                      [_EN, _ENO, ('InoutVars', _var('self', 3, _simple('Stack_job_t')))], result='bool')
          + _function('test_helper', 'A helper of the test.', [_EN, _ENO], result='bool')
          + _function('JiecTest_run', 'JiecUnit.', [_EN, _ENO], result='bool'))


def _header(rel):
    return '(*\n * $ jiecc ./{} -o ./x.xml -t omron\n *)\n'.format(rel)


class DocTest(unittest.TestCase):

    def test_split_doc(self):
        description, tags = api_reference.split_doc(
            'Line one.\n\tLine two. @input a The a.\n@return The result @ 3. @error If a &lt; 0.')
        self.assertEqual('Line one. Line two.', description)
        self.assertEqual([('input', 'a The a.'), ('return', 'The result @ 3.'), ('error', 'If a &lt; 0.')], tags)
        self.assertEqual(('', []), api_reference.split_doc(None))
        # "@in" is a tag of its own and is not the start of "@inout" or "@input".
        self.assertEqual([('in', 'a x'), ('inout', 'b y'), ('input', 'c z')],
                         api_reference.split_doc('@in a x @inout b y @input c z')[1])
        # "@in_out" is written in many sources; it is the same as "@inout".
        self.assertEqual(('Sum.', [('in_out', 'a x'), ('input', 'c z')]),
                         api_reference.split_doc('Sum. @in_out a x @input c z'))

    def test_first_sentence(self):
        self.assertEqual('Scale a value.', api_reference.first_sentence('Scale a value. scale(2.0, 3.0) = 6.0.'))
        self.assertEqual('Wrap 1.5 into 0.0 to 1.0.', api_reference.first_sentence('Wrap 1.5 into 0.0 to 1.0. Then stop.'))
        self.assertEqual('No period', api_reference.first_sentence('No period'))

    def test_type_text(self):
        def parse(xml):
            return ET.fromstring('<Type xmlns="{}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">{}</Type>'
                                 .format(_XMLNS, xml))
        self.assertEqual('string[512]', api_reference.type_text(parse(_simple('string[512]'))))
        self.assertEqual('array[*] of lreal', api_reference.type_text(parse(_OPEN_ARRAY)))
        self.assertEqual('array[0..7, 1..3] of dint', api_reference.type_text(parse(_FIXED_ARRAY)))
        self.assertEqual('', api_reference.type_text(None))

    def test_md_and_anchor(self):
        self.assertEqual('a &lt; b \\| c \\* d', api_reference.md('a < b | c * d'))
        self.assertEqual('stack__push', api_reference.anchor('Stack_*_push'))


class ReferenceTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.xml_dir = os.path.join(self.root, 'out')
        self.write('src/sys.iec', 'function jiec_quote: string\nend\n')
        self.write('src/alpha/alpha.iec', _header('src/alpha/alpha.iec')
                   + 'type\n\tAlpha_t: struct\n\t\tused_count: dint;\n\tend\nend\n'
                   + 'function Alpha_scale: lreal\nend\nfunction private_Alpha_help: bool\nend\n')
        self.write('src/beta/beta.iec', _header('src/beta/beta.iec') + 'function_block Beta_filter\nend\n')
        self.write('src/gamma/stack_template.iec',
                   '{#define _STACK_T_(T) Stack_@@T@@_t}\n{#define _STACK_PUSH_(T) Stack_@@T@@_push}\n')
        self.write('test/gamma/test_stack.iec', _header('test/gamma/test_stack.iec')
                   + 'DEFINE_CONFIGURATION\nfunction test_helper: bool\nend\n')
        # beta includes alpha and sys: its XML has their declarations too.
        self.write_xml('src/alpha/alpha', _SYS_QUOTE + _ALPHA_T + _ALPHA_SCALE + _ALPHA_PRIVATE)
        self.write_xml('src/beta/beta', _SYS_QUOTE + _ALPHA_T + _ALPHA_SCALE + _ALPHA_PRIVATE + _BETA_BLOCK)
        self.write_xml('test/gamma/test_stack', _SYS_QUOTE + _STACK)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.root, *rel.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)

    def write_xml(self, stem, body):
        self.write('out/omron/' + stem + '.xml', _HEAD + body + _TAIL)

    def read(self, name):
        with open(os.path.join(self.root, 'docs', 'api', name), encoding='utf-8', newline='') as f:
            return f.read()

    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = api_reference.main(['--xml-dir', self.xml_dir] + list(argv), root=self.root)
        return code, out.getvalue()

    def collect(self):
        libraries, errors = api_reference.collect(self.root, self.xml_dir)
        self.assertEqual([], errors)
        return libraries

    def test_each_name_is_listed_under_the_library_that_defines_it(self):
        libraries = self.collect()
        self.assertEqual(['alpha', 'beta', 'gamma', 'sys'], list(libraries))
        self.assertEqual(['Alpha_scale', 'Alpha_t'], [e.name for e in libraries['alpha']])
        self.assertEqual(['Beta_filter'], [e.name for e in libraries['beta']])
        self.assertEqual(['jiec_quote'], [e.name for e in libraries['sys']])

    def test_a_template_operation_is_listed_once_with_one_instance(self):
        entries = dict((e.name, e) for e in self.collect()['gamma'])
        # The helper of the test and the POU of JiecUnit are not listed.
        self.assertEqual(['Stack_*_push', 'Stack_*_t'], sorted(entries))
        self.assertEqual('Stack_dint_push', entries['Stack_*_push'].instance)
        self.assertEqual('struct', entries['Stack_*_t'].kind)

    def test_parameters(self):
        scale = dict((e.name, e) for e in self.collect()['alpha'])['Alpha_scale']
        self.assertEqual('Scale a value.', scale.summary)
        self.assertEqual('Scale a value. scale(2.0, 3.0) = 6.0. Use it for a gain.', scale.description)
        # en and eno are left out, and the order is the one of the declaration.
        self.assertEqual([('input_value', 'input', 'lreal', ''), ('table', 'inout', 'array[*] of lreal', ''),
                          ('gain', 'input', 'lreal', '1.0'), ('used_count', 'output', 'dint', '')],
                         [(p.name, p.direction, p.type_text, p.default) for p in scale.params])
        # The text of the tag of the POU wins; a parameter without a tag has the text of the variable.
        self.assertEqual('The value (a < b).', scale.params[0].doc)
        self.assertEqual('The gain. Default: 1.0.', scale.params[2].doc)
        self.assertEqual('The scaled value.', scale.returns)
        self.assertEqual(['If gain is 0.', 'If table is empty.'], scale.errors)

    def test_rendered_page(self):
        self.assertEqual(0, self.run_main('--update')[0])
        alpha = self.read('alpha.md')
        self.assertNotIn('\r', alpha)
        self.assertIn('| [`Alpha_scale`](#alpha_scale) | function | Scale a value. |', alpha)
        self.assertIn('function Alpha_scale(\n\tinput_value: lreal,\n\tinout table: array[*] of lreal,\n'
                      '\tgain: lreal := 1.0,\n\tout used_count: dint\n): lreal', alpha)
        self.assertIn('| `input_value` | input | `lreal` |  | The value (a &lt; b). |', alpha)
        self.assertIn('| `gain` | input | `lreal` | `1.0` | The gain. Default: 1.0. |', alpha)
        self.assertIn('**Returns** (`lreal`): The scaled value.', alpha)
        self.assertIn('**Error** (`eno` is false): If gain is 0.', alpha)
        self.assertIn('| `grid_values` | `array[0..7, 1..3] of dint` | The grid a\\|b. |', alpha)
        self.assertNotIn('private_Alpha_help', alpha)
        self.assertNotIn('| `en', alpha)
        gamma = self.read('gamma.md')
        self.assertIn('### `Stack_*_push`', gamma)
        self.assertIn('It is shown here for the instance `Stack_dint_push`.', gamma)
        self.assertIn('function block', self.read('beta.md'))
        self.assertIn('| [alpha](alpha.md) | 1 | 0 | 1 |', self.read('README.md'))

    def test_check_and_update(self):
        self.assertEqual(1, self.run_main('--check')[0])
        code, out = self.run_main('--update')
        self.assertEqual(0, code)
        self.assertIn('5 written, 0 removed, 0 unchanged', out)
        self.assertEqual(0, self.run_main('--check')[0])
        self.assertIn('0 written, 0 removed, 5 unchanged', self.run_main('--update')[1])

        # A changed doc pragma and a page that no library makes are both found.
        self.write_xml('src/beta/beta', _SYS_QUOTE + _ALPHA_T + _ALPHA_SCALE
                       + _BETA_BLOCK.replace('A filter.', 'A better filter.'))
        self.write('docs/api/old.md', 'old\n')
        code, out = self.run_main('--check')
        self.assertEqual(1, code)
        self.assertIn('docs/api/beta.md does not match', out)
        self.assertIn('docs/api/old.md is not made from any library', out)
        self.assertNotIn('alpha.md', out)
        self.assertIn('1 written, 1 removed, 4 unchanged', self.run_main('--update')[1])
        self.assertFalse(os.path.exists(os.path.join(self.root, 'docs', 'api', 'old.md')))
        self.assertEqual(0, self.run_main('--check')[0])

    def test_missing_xml_is_an_error(self):
        os.remove(os.path.join(self.xml_dir, 'omron', 'src', 'beta', 'beta.xml'))
        code, out = self.run_main('--check')
        self.assertEqual(2, code)
        self.assertIn('no XML', out)
        self.assertEqual(2, api_reference.main(['--xml-dir', os.path.join(self.root, 'nowhere')], root=self.root))

    def test_a_name_that_no_source_defines_is_an_error(self):
        self.write_xml('src/beta/beta', _BETA_BLOCK + _function('Unknown_thing', 'Who made it?', [_EN, _ENO]))
        code, out = self.run_main('--check')
        self.assertEqual(2, code)
        self.assertIn('cannot tell the library of Unknown_thing', out)

    def test_pasted_forms(self):
        forms = api_reference.pasted_forms('\tfunction dtype@@_to_@@dtype: dtype\nfunction plain_name: bool\n')
        self.assertEqual(['*_to_*'], list(forms))
        self.assertTrue(forms['*_to_*'].match('udint_to_udint'))


if __name__ == '__main__':
    unittest.main()
