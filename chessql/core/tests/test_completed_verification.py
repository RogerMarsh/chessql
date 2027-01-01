# test_completed_verification.py
# Copyright 2026 Roger Marsh
# Licence: See LICENCE (BSD licence)

"""Verify completed nodes are validated through verify_children_and_set_types."""

import unittest

from .. import parser
from ..basenode import NodeError


class CompletedVerificationTest(unittest.TestCase):
    """Tests that nodes closed by compound/target/function ends are verified."""

    def _assert_all_completed_verified(self, query):
        container = parser.parse(query)
        trace = []
        container.parse_tree_node(trace=trace)
        unverified = [
            node.__class__.__name__
            for _, node in trace
            if node.completed and node not in container.verified
        ]
        self.assertEqual(unverified, [])

    def test_invalid_parenthesized_filter_under_comment_symbol_rejected(self):
        with self.assertRaisesRegex(
            NodeError, "'ParenthesisLeft' expects one child filter but has 2"
        ):
            parser.parse('cql() /// (Event "Open")')

    def test_valid_parenthesized_filter_under_comment_symbol_verified(self):
        for query in (
            'cql() /// (event "Open")',
            'cql() /// (event "Open") ',
            'cql() /// (event "Open")\n',
            'cql() /// (event "Open")\n\n',
            'cql() /// (event "Open") k',
        ):
            with self.subTest(query=query):
                self._assert_all_completed_verified(query)

    def test_function_call_completed_and_verified(self):
        self._assert_all_completed_verified("cql() function x(){k} x()")

    def test_target_conditions_completed_and_verified(self):
        self._assert_all_completed_verified("cql() a -- d4(check)")

    def test_invalid_parenthesized_filter_in_target_conditions_rejected(self):
        with self.assertRaisesRegex(
            NodeError, "'ParenthesisLeft' expects one child filter but has 2"
        ):
            parser.parse('cql() a -- d4((Event "Open"))')
