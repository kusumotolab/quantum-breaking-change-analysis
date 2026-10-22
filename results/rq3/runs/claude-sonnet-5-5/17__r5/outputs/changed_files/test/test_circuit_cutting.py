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
                    "circuit": "gASVHR0AAAAAAACMHXFpc2tpdC5jaXJjdWl0LnF1YW50dW1jaXJjdWl0lIwOUXVhbnR1bUNpcmN1\naXSUk5QpgZR9lCiMCl9iYXNlX25hbWWUjAxjaXJjdWl0LTE1NDOUjARuYW1llGgGjAxfYnVpbGRl\ncl9hcGmUaACMG19PdXRlckNpcmN1aXRTY29wZUludGVyZmFjZZSTlCmBlE59lIwHY2lyY3VpdJRo\nA3OGlGKMD19vcF9zdGFydF90aW1lc5ROjBRfY29udHJvbF9mbG93X3Njb3Blc5RdlIwFcXJlZ3OU\nXZSMHnFpc2tpdC5jaXJjdWl0LnF1YW50dW1yZWdpc3RlcpSMD1F1YW50dW1SZWdpc3RlcpSTlCmB\nlCiMAXGUSwWKCLe4BNlNVliAjBdRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKZRdlChoFIwFUXViaXSU\nk5QpgZROfZQojAVfcmVwcpSMIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAwKZSMCV9y\nZWdpc3RlcpRoF4wGX2luZGV4lEsAjAVfaGFzaJSKCGtNWBes4VTqdYaUYmgcKYGUTn2UKGgfjCFR\ndWJpdChRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKSwgMSmUaCFoF2giSwFoI4oIxLSoAHaqpER1hpRi\naBwpgZROfZQoaB+MIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAyKZRoIWgXaCJLAmgj\niggdHPlpg1jqYXWGlGJoHCmBlE59lChoH4whUXViaXQoUXVhbnR1bVJlZ2lzdGVyKDUsICdxJyks\nIDMplGghaBdoIksDaCOKCO+4Xc2bpwIedYaUYmgcKYGUTn2UKGgfjCFRdWJpdChRdWFudHVtUmVn\naXN0ZXIoNSwgJ3EnKSwgNCmUaCFoF2giSwRoI4oISCCutmVwUnh1hpRiZXSUYmGMBWNyZWdzlF2U\njCBxaXNraXQuY2lyY3VpdC5jbGFzc2ljYWxyZWdpc3RlcpSMEUNsYXNzaWNhbFJlZ2lzdGVylJOU\nKYGUKIwBY5RLBYoIXLLQhrAnxbiMGUNsYXNzaWNhbFJlZ2lzdGVyKDUsICdjJymUXZQoaDiMBUNs\nYml0lJOUKYGUTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAwKZRoIWg7\naCJLAGgjigj4oBefgubMiHWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIo\nNSwgJ2MnKSwgMSmUaCFoO2giSwFoI4oIUQhoiEyvHON1hpRiaEApgZROfZQoaB+MI0NsYml0KENs\nYXNzaWNhbFJlZ2lzdGVyKDUsICdjJyksIDIplGghaDtoIksCaCOKCCOlzGuo4ypidYaUYmhAKYGU\nTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAzKZRoIWg7aCJLA2gjigh8\nDB1Vcqx6vHWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIoNSwgJ2MnKSwg\nNCmUaCFoO2giSwRoI4oITqmBuIr7knh1hpRiZXSUYmGMDl9xdWJpdF9pbmRpY2VzlH2UKGgdaACM\nDEJpdExvY2F0aW9uc5STlEsAXZRoF0sAhpRhhpSBlGglaFlLAV2UaBdLAYaUYYaUgZRoKWhZSwJd\nlGgXSwKGlGGGlIGUaC1oWUsDXZRoF0sDhpRhhpSBlGgxaFlLBF2UaBdLBIaUYYaUgZR1jA5fY2xi\naXRfaW5kaWNlc5R9lChoQWhZSwBdlGg7SwCGlGGGlIGUaEVoWUsBXZRoO0sBhpRhhpSBlGhJaFlL\nAl2UaDtLAoaUYYaUgZRoTWhZSwNdlGg7SwOGlGGGlIGUaFFoWUsEXZRoO0sEhpRhhpSBlHWMBV9k\nYXRhlIwicWlza2l0Ll9hY2NlbGVyYXRlLnF1YW50dW1fY2lyY3VpdJSMC0NpcmN1aXREYXRhlJOU\nKF2UKGgdaCVoKWgtaDFlXZQoaEFoRWhJaE1oUWVOSy50lFKUKIwicWlza2l0Ll9hY2NlbGVyYXRl\nLnF1YW50dW1fY2lyY3VpdJSMEkNpcmN1aXRJbnN0cnVjdGlvbpSTlIwocWlza2l0LmNpcmN1aXQu\nbGlicmFyeS5zdGFuZGFyZF9nYXRlcy5yeZSMBlJZR2F0ZZSTlCmBlH2UKIwLX2RlZmluaXRpb26U\nTowFX25hbWWUjAJyeZSMC19udW1fcXViaXRzlEsBjAtfbnVtX2NsYml0c5RLAIwHX3BhcmFtc5Rd\nlIwVbnVtcHkuY29yZS5tdWx0aWFycmF5lIwGc2NhbGFylJOUjAVudW1weZSMBWR0eXBllJOUjAJm\nOJSJiIeUUpQoSwOMATyUTk5OSv////9K/////0sAdJRiQwhmcy04UsHwP5SGlFKUYYwGX2xhYmVs\nlE6MCl9jb25kaXRpb26UTowJX2R1cmF0aW9ulE6MBV91bml0lIwCZHSUdWJoHYWUKYeUgZRokmiu\nKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZnMtOFLB8D+UhpRSlGFoqU5o\nqk5oq05orGitdWJoJYWUKYeUgZRosmi4KYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2U\naJ1oo0MIZXMtOFLBAECUhpRSlGFoqU5oqk5oq05orGitdWJoKYWUKYeUgZRovGjCKYeUYmiOaJEp\ngZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZXMtOFLBAECUhpRSlGFoqU5oqk5oq05orGit\ndWJoLYWUKYeUgZRoxmjMKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UaJ1oo0MIZnMt\nOFLB8D+UhpRSlGFoqU5oqk5oq05orGitdWJoMYWUKYeUgZRo0GjWKYeUYmiOjBZxaXNraXQuY2ly\nY3VpdC5iYXJyaWVylIwHQmFycmllcpSTlCmBlH2UKGipTmiVjAdiYXJyaWVylGiXSwVomEsAaJld\nlGiqTmiUTmirTmisaK11YihoHWglaCloLWgxdJQph5SBlGjdaOEph5RiaI6MCWZ1bmN0b29sc5SM\nB3BhcnRpYWyUk5SMJ3Fpc2tpdC5jaXJjdWl0LmxpYnJhcnkuc3RhbmRhcmRfZ2F0ZXMueJSMBkNY\nR2F0ZZSTlIWUUpQoaOopfZROdJRiKVKUaCloHYaUKYeUgZRo72jwKYeUYmiOjChxaXNraXQuY2ly\nY3VpdC5saWJyYXJ5LnN0YW5kYXJkX2dhdGVzLnJ6lIwGUlpHYXRllJOUKYGUfZQoaJROaJWMAnJ6\nlGiXSwFomEsAaJldlIwicWlza2l0LmNpcmN1aXQucGFyYW1ldGVyZXhwcmVzc2lvbpSME1BhcmFt\nZXRlckV4cHJlc3Npb26Uk5QpgZROfZQojBJfcGFyYW1ldGVyX3N5bWJvbHOUfZSMGHFpc2tpdC5j\naXJjdWl0LnBhcmFtZXRlcpSMCVBhcmFtZXRlcpSTlCmBlIwDzrMxlIwEdXVpZJSMBFVVSUSUk5Qp\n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\nfZRqugEAAGrAAQAAc2oUAQAAKGq7AQAAarwBAACGlJGUahcBAABqDwEAAENLAQAACwABAACADwAA\nAAIAAIAAAAAAAQAAAAAAAAAyAQAAAAAAAAADAACADQAAAAADAAAAAAAAAM6yMQQAAIAAAAAAAQAA\nAAAAAAAxlIWUUpRqGwEAAH2UarsBAABqugEAAHN1hpRiYWipTmiqTmirTmisaK11YmgxhZQph5SB\nlGpQAgAAal0CAAAph5RiaI5okSmBlH2UKGiUTmiVaJZol0sBaJhLAGiZXZRonWijQwhmcy04UsHw\nv5SGlFKUYWipTmiqTmirTmisaK11YmgxhZQph5SBlGphAgAAamcCAAAph5RiaI5o3CmBlH2UKGip\nTmiVaN9ol0sFaJhLAGiZXZRoqk5olE5oq05orGitdWIoaB1oJWgpaC1oMXSUKYeUgZRqawIAAGpu\nAgAAKYeUYmiOaOeMFnFpc2tpdC5jaXJjdWl0Lm1lYXN1cmWUjAdNZWFzdXJllJOUhZRSlChqdAIA\nACl9lE50lGIpUpRoHYWUaFGFlIeUgZRqeQIAAGp6AgAAansCAACHlGJojmp5AgAAaCWFlGhNhZSH\nlIGUankCAABqfwIAAGqAAgAAh5RiaI5qeQIAAGgphZRoSYWUh5SBlGp5AgAAaoQCAABqhQIAAIeU\nYmiOankCAABoLYWUaEWFlIeUgZRqeQIAAGqJAgAAaooCAACHlGJojmp5AgAAaDGFlGhBhZSHlIGU\nankCAABqjgIAAGqPAgAAh5RiZYwJX2FuY2lsbGFzlF2UjA1fY2FsaWJyYXRpb25zlIwLY29sbGVj\ndGlvbnOUjAtkZWZhdWx0ZGljdJSTlIwIYnVpbHRpbnOUjARkaWN0lJOUhZRSlIwQX3BhcmFtZXRl\ncl90YWJsZZSMHXFpc2tpdC5jaXJjdWl0LnBhcmFtZXRlcnRhYmxllIwOUGFyYW1ldGVyVGFibGWU\nk5QpgZROfZQojAZfdGFibGWUfZQoagUBAABqnwIAAIwTUGFyYW1ldGVyUmVmZXJlbmNlc5STlCmB\nlF2UKGj3SwCGlGoqAQAASwCGlGpDAQAASwCGlGpcAQAASwCGlGp1AQAASwCGlGqOAQAASwCGlGVi\naroBAABqpwIAACmBlF2UKGq0AQAASwCGlGrhAQAASwCGlGoGAgAASwCGlGorAgAASwCGlGpQAgAA\nSwCGlGVidYwFX2tleXOUj5QoagUBAABqugEAAJCMBl9uYW1lc5R9lChqBgEAAGoFAQAAarsBAABq\nugEAAHV1hpRijAtfcGFyYW1ldGVyc5RdlChqugEAAGoFAQAAZYwHX2xheW91dJROjA1fZ2xvYmFs\nX3BoYXNllEcAAAAAAAAAAIwIZHVyYXRpb26UTowEdW5pdJRorYwJX21ldGFkYXRhlH2UdWIu\n",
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
