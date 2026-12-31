import io
import unittest
import zipfile

import flint

from verify import check_block, count, integer, load_blocks, load_rows


# Two nonempty bands. The second has two pieces and one interpolation.
X = 5120000000000000000
ROW = dict(idx="sample", x=str(X), fmin="-0.813516", fmax="0.920769",
           mLo="-83", mHi="94", T1max="100", pieces="3", Nzeros="29")
BLOCK = f"""grid_params: x0:{X}
executing prepare_data...
T0: 0 T1: 15
Nzeros: 1
executing trigs_interpol...
executing prepare_data...
T0: 15 T1: 100
Nzeros: 20
executing prepare_data...
T0: 15 T1: 100
Nzeros: 8
executing trigs_interpol...
-0.813516 < f(x) < 0.920769
for x in [{X}, {2*X}]
"""


class ReplayTests(unittest.TestCase):
    def test_table_and_receipt_binding(self):
        rows, logs = load_rows()
        self.assertEqual((len(rows), len(logs)), (31, 4))
        self.assertEqual(len({r["T1max"] for r in rows}), 29)

    def test_bad_dnb_member(self):
        _, logs = load_rows()
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as outer:
            outer.writestr("netpub/dnb~files/3973-data.zip", b"bad archive")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            load_blocks(archive, logs)

    def test_main_term_rounding_fails(self):
        rows, _ = load_rows()
        failures = []
        with flint.ctx.workprec(128):
            for row in rows:
                u = flint.arb(int(row["T1max"])) / (2 * flint.arb.pi())
                smooth = u * (u.log() - 1) + flint.arb(7) / 8
                nearest = integer((smooth + flint.arb(1) / 2).floor())
                if nearest != int(row["Nzeros"]):
                    failures.append((int(row["idx"]), nearest))
        self.assertEqual([idx for idx, _ in failures], [4, 5, 10, 13, 15, 16, 24])
        self.assertEqual(failures[0], (4, 125581342))
        self.assertEqual(count(52800000), 125581343)

    def test_exact_integer_only(self):
        self.assertEqual([count(t) for t in (0, 14, 15, 100)], [0, 0, 1, 29])
        for value in ("1.5", "1 +/- 0.001", "1 +/- 2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                integer(flint.arb(value))

    def test_split_round_and_closed_endpoints(self):
        self.assertEqual(check_block(ROW, BLOCK), 2)

    def test_same_sum_wrong_bands(self):
        moved = BLOCK.replace("Nzeros: 1\n", "Nzeros: 2\n").replace("Nzeros: 8", "Nzeros: 7")
        with self.assertRaisesRegex(ValueError, "logged 2, counted 1"):
            check_block(ROW, moved)

    def test_gap_overlap_mixed_and_duplicate(self):
        for text in (BLOCK.replace("T0: 15", "T0: 16"), BLOCK.replace("T0: 15", "T0: 14"),
                     BLOCK.replace("T0: 15", "T0: 16", 1),
                     BLOCK.replace("Nzeros: 20", "Nzeros: 20\nNzeros: 20"),
                     BLOCK + "executing prepare_data...\n"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_block(ROW, text)

    def test_subunit_misses_at_large_endpoints(self):
        for text in (BLOCK.replace(f"[{X},", f"[{X}.000001,"),
                     BLOCK.replace(f"{2*X}]", f"{2*X-1}.999999]")):
            with self.assertRaisesRegex(ValueError, "incomplete x interval"):
                check_block(ROW, text)

    def test_wrong_cutoff_pieces_extrema_or_zero_margin(self):
        for change in (dict(T1max="101"), dict(pieces="4"), dict(fmin="-0.813517")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_block({**ROW, **change}, BLOCK)
        with self.assertRaisesRegex(ValueError, "rounding margin"):
            check_block(dict(ROW, fmax="0.94"), BLOCK.replace("0.920769", "0.94"))


if __name__ == "__main__":
    unittest.main()
