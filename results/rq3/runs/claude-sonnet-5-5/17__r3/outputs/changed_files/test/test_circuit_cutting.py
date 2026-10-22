import json
import os
import sys
import unittest

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)
from app import create_app


class FlaskClientTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client(use_cookies=True)

    def tearDown(self):
        self.app_context.pop()

    def test_automatic_cutting(self):
        response = self.client.post(
            "/cutCircuits",
            data=json.dumps(
                {
                    "circuit": 'OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[4];\ncreg meas[4];\nh q[0];\ncx q[0],q[1];\ncx q[1],q[2];\ncx q[2],q[3];\nbarrier q[0],q[1],q[2],q[3];\nmeasure q[0] -> meas[0];\nmeasure q[1] -> meas[1];\nmeasure q[2] -> meas[2];\nmeasure q[3] -> meas[3];\n',
                    "method": "automatic",
                    "max_subcircuit_width": 3,
                    "max_num_subcircuits": 2,
                    "max_cuts": 2,
                    "circuit_format": "openqasm2",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        print(response.get_json())

    def test_automatic_cutting_qasm3(self):
        response = self.client.post(
            "/cutCircuits",
            data=json.dumps(
                {
                    "circuit": 'OPENQASM 3;\ninclude "stdgates.inc";\nbit[4] meas;\nqubit[4] _all_qubits;\nlet q = _all_qubits[0:3];\nh q[0];\ncx q[0], q[1];\ncx q[1], q[2];\ncx q[2], q[3];\nmeas[0] = measure q[0];\nmeas[1] = measure q[1];\nmeas[2] = measure q[2];\nmeas[3] = measure q[3];\n',
                    "method": "automatic",
                    "max_subcircuit_width": 3,
                    "max_num_subcircuits": 2,
                    "max_cuts": 2,
                    "circuit_format": "openqasm3",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        print(response.get_json())

    def test_automatic_cutting_qiskit(self):
        response = self.client.post(
            "/cutCircuits",
            data=json.dumps(
                {
                    "max_subcircuit_width": 4,
                    "circuit": "gASVpxwAAAAAAACMHXFpc2tpdC5jaXJjdWl0LnF1YW50dW1jaXJjdWl0lIwOUXVhbnR1bUNpcmN1\naXSUk5QpgZR9lCiMCl9iYXNlX25hbWWUjAxjaXJjdWl0LTE1NDOUjARuYW1llGgGjAxfYnVpbGRl\ncl9hcGmUaACMG19PdXRlckNpcmN1aXRTY29wZUludGVyZmFjZZSTlCmBlE59lIwHY2lyY3VpdJRo\nA3OGlGKMD19vcF9zdGFydF90aW1lc5ROjBRfY29udHJvbF9mbG93X3Njb3Blc5RdlIwFcXJlZ3OU\nXZSMHnFpc2tpdC5jaXJjdWl0LnF1YW50dW1yZWdpc3RlcpSMD1F1YW50dW1SZWdpc3RlcpSTlCmB\nlCiMAXGUSwWKCDA+eNA7PjErjBdRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKZRdlChoFIwFUXViaXSU\nk5QpgZROfZQojAVfcmVwcpSMIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAwKZSMCV9y\nZWdpc3RlcpRoF4wGX2luZGV4lEsAjAVfaGFzaJSKCCiGNogvOBJHdYaUYmgcKYGUTn2UKGgfjCFR\ndWJpdChRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKSwgMSmUaCFoF2giSwFoI4oIge2GcfkAYqF1hpRi\naBwpgZROfZQoaB+MIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAyKZRoIWgXaCJLAmgj\nighTiutUVTVwIHWGlGJoHCmBlE59lChoH4whUXViaXQoUXVhbnR1bVJlZ2lzdGVyKDUsICdxJyks\nIDMplGghaBdoIksDaCOKCKzxOz4f/r96dYaUYmgcKYGUTn2UKGgfjCFRdWJpdChRdWFudHVtUmVn\naXN0ZXIoNSwgJ3EnKSwgNCmUaCFoF2giSwRoI4oIfo6goTdN2DZ1hpRiZXSUYmGMBWNyZWdzlF2U\njCBxaXNraXQuY2lyY3VpdC5jbGFzc2ljYWxyZWdpc3RlcpSMEUNsYXNzaWNhbFJlZ2lzdGVylJOU\nKYGUKIwBY5RLBYoI6wBwDSuOlM+MGUNsYXNzaWNhbFJlZ2lzdGVyKDUsICdjJymUXZQoaDiMBUNs\nYml0lJOUKYGUTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAwKZRoIWg7\naCJLAGgjigiyi5wLCvt0zXWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIo\nNSwgJ2MnKSwgMSmUaCFoO2giSwFoI4oIhCgBbyJKjYl1hpRiaEApgZROfZQoaB+MI0NsYml0KENs\nYXNzaWNhbFJlZ2lzdGVyKDUsICdjJyksIDIplGghaDtoIksCaCOKCN2PUdgv+NKmdYaUYmhAKYGU\nTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAzKZRoIWg7aCJLA2gjigiv\nLLY7SEfrYnWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIoNSwgJ2MnKSwg\nNCmUaCFoO2giSwRoI4oICJQGJRIQO711hpRiZXSUYmGMDl9xdWJpdF9pbmRpY2VzlH2UKGgdaACM\nDEJpdExvY2F0aW9uc5STlEsAXZRoF0sAhpRhhpSBlGglaFlLAV2UaBdLAYaUYYaUgZRoKWhZSwJd\nlGgXSwKGlGGGlIGUaC1oWUsDXZRoF0sDhpRhhpSBlGgxaFlLBF2UaBdLBIaUYYaUgZR1jA5fY2xi\naXRfaW5kaWNlc5R9lChoQWhZSwBdlGg7SwCGlGGGlIGUaEVoWUsBXZRoO0sBhpRhhpSBlGhJaFlL\nAl2UaDtLAoaUYYaUgZRoTWhZSwNdlGg7SwOGlGGGlIGUaFFoWUsEXZRoO0sEhpRhhpSBlHWMBV9k\nYXRhlIwicWlza2l0Ll9hY2NlbGVyYXRlLnF1YW50dW1fY2lyY3VpdJSMC0NpcmN1aXREYXRhlJOU\nKF2UKGgdaCVoKWgtaDFlXZQoaEFoRWhJaE1oUWVOSy50lFKUKIwicWlza2l0Ll9hY2NlbGVyYXRl\nLnF1YW50dW1fY2lyY3VpdJSMEkNpcmN1aXRJbnN0cnVjdGlvbpSTlIwocWlza2l0LmNpcmN1aXQu\nbGlicmFyeS5zdGFuZGFyZF9nYXRlcy5yeZSMBlJZR2F0ZZSTlCmBlH2UKIwLX2RlZmluaXRpb26U\nTowFX25hbWWUjAJyeZSMC19udW1fcXViaXRzlEsBjAtfbnVtX2NsYml0c5RLAIwHX3BhcmFtc5Rd\nlIwVbnVtcHkuY29yZS5tdWx0aWFycmF5lIwGc2NhbGFylJOUjAVudW1weZSMBWR0eXBllJOUjAJm\nOJSJiIeUUpQoSwOMATyUTk5OSv////9K/////0sAdJRiQwhmcy04UsHwP5SGlFKUYYwGX2xhYmVs\nlE6MCl9jb25kaXRpb26UTowJX2R1cmF0aW9ulE6MBV91bml0lIwCZHSUdWJoHYWUKYeUgZRokmiu\nKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZnMtOFLB8D+UhpRSlGFoqU5o\nqk5oq05orGitdWJoJYWUKYeUgZRosmi4KYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2U\naJ1oo0MIZXMtOFLBAECUhpRSlGFoqU5oqk5oq05orGitdWJoKYWUKYeUgZRovGjCKYeUYmiOaJEp\ngZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZXMtOFLBAECUhpRSlGFoqU5oqk5oq05orGit\ndWJoLYWUKYeUgZRoxmjMKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZnMt\nOFLB8D+UhpRSlGFoqU5oqk5oq05orGitdWJoMYWUKYeUgZRo0GjWKYeUYmiOjBZxaXNraXQuY2ly\nY3VpdC5iYXJyaWVylIwHQmFycmllcpSTlCmBlH2UKGipTmiVjAdiYXJyaWVylGiXSwVomEsAaJld\nlGiqTmiUTmirTmisaK11YihoHWglaCloLWgxdJQph5SBlGjdaOEph5RiaI6MCWZ1bmN0b29sc5SM\nB3BhcnRpYWyUk5SMJ3Fpc2tpdC5jaXJjdWl0LmxpYnJhcnkuc3RhbmRhcmRfZ2F0ZXMueJSMBkNY\nR2F0ZZSTlIWUUpQoaOopfZROdJRiKVKUaCloHYaUKYeUgZRo72jwKYeUYmiOjChxaXNraXQuY2ly\nY3VpdC5saWJyYXJ5LnN0YW5kYXJkX2dhdGVzLnJ6lIwGUlpHYXRllJOUKYGUfZQoaJROaJWMAnJ6\nlGiXSwFomEsAaJldlIwicWlza2l0LmNpcmN1aXQucGFyYW1ldGVyZXhwcmVzc2lvbpSME1BhcmFt\nZXRlckV4cHJlc3Npb26Uk5QpgZROfZQojBJfcGFyYW1ldGVyX3N5bWJvbHOUfZSMGHFpc2tpdC5j\naXJjdWl0LnBhcmFtZXRlcpSMCVBhcmFtZXRlcpSTlCmBlIwDzrMxlIwEdXVpZJSMBFVVSUSUk5Qp\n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\nAAAALTIBAAAAAAAAAAMAAIANAAAAAAMAAAAAAAAAzrMxBAAAgAAAAAABAAAAAAAAADGUhZRSlGob\nAQAAfZRqBgEAAGoFAQAAc3WGlGJhaKlOaKpOaKtOaKxorXViaDGFlCmHlIGUakgCAABqVQIAACmH\nlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlGidaKNDCGZzLThSwfC/lIaUUpRhaKlOaKpO\naKtOaKxorXViaDGFlCmHlIGUalkCAABqXwIAACmHlGJojmjcKYGUfZQoaKlOaJVo32iXSwVomEsA\naJldlGiqTmiUTmirTmisaK11YihoHWglaCloLWgxdJQph5SBlGpjAgAAamYCAAAph5RiaI5o54wW\ncWlza2l0LmNpcmN1aXQubWVhc3VyZZSMB01lYXN1cmWUk5SFlFKUKGpsAgAAKX2UTnSUYilSlGgd\nhZRoUYWUh5SBlGpxAgAAanICAABqcwIAAIeUYmiOanECAABoJYWUaE2FlIeUgZRqcQIAAGp3AgAA\nangCAACHlGJojmpxAgAAaCmFlGhJhZSHlIGUanECAABqfAIAAGp9AgAAh5RiaI5qcQIAAGgthZRo\nRYWUh5SBlGpxAgAAaoECAABqggIAAIeUYmiOanECAABoMYWUaEGFlIeUgZRqcQIAAGqGAgAAaocC\nAACHlGJljAlfYW5jaWxsYXOUXZSMDV9jYWxpYnJhdGlvbnOUjAtjb2xsZWN0aW9uc5SMC2RlZmF1\nbHRkaWN0lJOUjAhidWlsdGluc5SMBGRpY3SUk5SFlFKUjBBfcGFyYW1ldGVyX3RhYmxllIwdcWlz\na2l0LmNpcmN1aXQucGFyYW1ldGVydGFibGWUjA5QYXJhbWV0ZXJUYWJsZZSTlCmBlE59lCiMBl90\nYWJsZZR9lGoFAQAAapcCAACME1BhcmFtZXRlclJlZmVyZW5jZXOUk5QpgZRdlCho90sAhpRqKgEA\nAEsAhpRqQwEAAEsAhpRqXAEAAEsAhpRqdQEAAEsAhpRqjgEAAEsAhpRqtAEAAEsAhpRq2QEAAEsA\nhpRq/gEAAEsAhpRqIwIAAEsAhpRqSAIAAEsAhpRlYnOMBV9rZXlzlI+UKGoFAQAAkIwGX25hbWVz\nlH2UagYBAABqBQEAAHN1hpRijAtfcGFyYW1ldGVyc5ROjAdfbGF5b3V0lE6MDV9nbG9iYWxfcGhh\nc2WURwAAAAAAAAAAjAhkdXJhdGlvbpROjAR1bml0lGitjAlfbWV0YWRhdGGUfZR1Yi4=\n",
                    "method": "automatic",
                    "max_num_subcircuits": 2,
                    "max_cuts": 3,
                    "circuit_format": "qiskit",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        print(response.get_json())
