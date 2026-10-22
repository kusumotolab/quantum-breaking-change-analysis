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
                    "circuit": "gASVWhMAAAAAAACMHXFpc2tpdC5jaXJjdWl0LnF1YW50dW1jaXJjdWl0lIwOUXVhbnR1bUNpcmN1\naXSUk5QpgZR9lCiMCl9iYXNlX25hbWWUjAxjaXJjdWl0LTE1NDOUjARuYW1llGgGjAxfYnVpbGRl\ncl9hcGmUaACMG19PdXRlckNpcmN1aXRTY29wZUludGVyZmFjZZSTlCmBlE59lIwHY2lyY3VpdJRo\nA3OGlGKMD19vcF9zdGFydF90aW1lc5ROjBRfY29udHJvbF9mbG93X3Njb3Blc5RdlIwFcXJlZ3OU\nXZSMHnFpc2tpdC5jaXJjdWl0LnF1YW50dW1yZWdpc3RlcpSMD1F1YW50dW1SZWdpc3RlcpSTlCmB\nlCiMAXGUSwWKCGo3rjWcR+/1jBdRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKZRdlChoFIwFUXViaXSU\nk5QpgZROfZQojAVfcmVwcpSMIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAwKZSMCV9y\nZWdpc3RlcpRoF4wGX2luZGV4lEsAjAVfaGFzaJSKCEYLsFwdUYaJdYaUYmgcKYGUTn2UKGgfjCFR\ndWJpdChRdWFudHVtUmVnaXN0ZXIoNSwgJ3EnKSwgMSmUaCFoF2giSwFoI4oIn3IARucZ1uN1hpRi\naBwpgZROfZQoaB+MIVF1Yml0KFF1YW50dW1SZWdpc3Rlcig1LCAncScpLCAyKZRoIWgXaCJLAmgj\nighxD2Wp/2jun3WGlGJoHCmBlE59lChoH4whUXViaXQoUXVhbnR1bVJlZ2lzdGVyKDUsICdxJyks\nIDMplGghaBdoIksDaCOKCMp2tRINFzS9dYaUYmgcKYGUTn2UKGgfjCFRdWJpdChRdWFudHVtUmVn\naXN0ZXIoNSwgJ3EnKSwgNCmUaCFoF2giSwRoI4oInBMadiVmTHl1hpRiZXSUYmGMBWNyZWdzlF2U\njCBxaXNraXQuY2lyY3VpdC5jbGFzc2ljYWxyZWdpc3RlcpSMEUNsYXNzaWNhbFJlZ2lzdGVylJOU\nKYGUKIwBY5RLBYoINf2vExZs42eMGUNsYXNzaWNhbFJlZ2lzdGVyKDUsICdjJymUXZQoaDiMBUNs\nYml0lJOUKYGUTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAwKZRoIWg7\naCJLAGgjiggWCflHY2lDUnWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIo\nNSwgJ2MnKSwgMSmUaCFoO2giSwFoI4oIb3BJMS0yk6x1hpRiaEApgZROfZQoaB+MI0NsYml0KENs\nYXNzaWNhbFJlZ2lzdGVyKDUsICdjJyksIDIplGghaDtoIksCaCOKCEENrpRFgatodYaUYmhAKYGU\nTn2UKGgfjCNDbGJpdChDbGFzc2ljYWxSZWdpc3Rlcig1LCAnYycpLCAzKZRoIWg7aCJLA2gjigia\ndP79Ui/xhXWGlGJoQCmBlE59lChoH4wjQ2xiaXQoQ2xhc3NpY2FsUmVnaXN0ZXIoNSwgJ2MnKSwg\nNCmUaCFoO2giSwRoI4oI89tO5xz4QOB1hpRiZXSUYmGMDl9xdWJpdF9pbmRpY2VzlH2UKGgdaACM\nDEJpdExvY2F0aW9uc5STlEsAXZRoF0sAhpRhhpSBlGglaFlLAV2UaBdLAYaUYYaUgZRoKWhZSwJd\nlGgXSwKGlGGGlIGUaC1oWUsDXZRoF0sDhpRhhpSBlGgxaFlLBF2UaBdLBIaUYYaUgZR1jA5fY2xi\naXRfaW5kaWNlc5R9lChoQWhZSwBdlGg7SwCGlGGGlIGUaEVoWUsBXZRoO0sBhpRhhpSBlGhJaFlL\nAl2UaDtLAoaUYYaUgZRoTWhZSwNdlGg7SwOGlGGGlIGUaFFoWUsEXZRoO0sEhpRhhpSBlHWMBV9k\nYXRhlIwicWlza2l0Ll9hY2NlbGVyYXRlLnF1YW50dW1fY2lyY3VpdJSMC0NpcmN1aXREYXRhlJOU\nKF2UKGgdaCVoKWgtaDFlXZQoaEFoRWhJaE1oUWVOSy50lFKUKIwicWlza2l0Ll9hY2NlbGVyYXRl\nLnF1YW50dW1fY2lyY3VpdJSMEkNpcmN1aXRJbnN0cnVjdGlvbpSTlIwocWlza2l0LmNpcmN1aXQu\nbGlicmFyeS5zdGFuZGFyZF9nYXRlcy5yeZSMBlJZR2F0ZZSTlCmBlH2UKIwLX2RlZmluaXRpb26U\nTowFX25hbWWUjAJyeZSMC19udW1fcXViaXRzlEsBjAtfbnVtX2NsYml0c5RLAIwHX3BhcmFtc5Rd\nlEc/8MFSOC1zZWGMBl9sYWJlbJROjApfY29uZGl0aW9ulE6MCV9kdXJhdGlvbpROjAVfdW5pdJSM\nAmR0lHViaB2FlCmHlIGUaJJooCmHlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEc/8MFS\nOC1zZWFom05onE5onU5onmifdWJoJYWUKYeUgZRopGinKYeUYmiOaJEpgZR9lCholE5olWiWaJdL\nAWiYSwBomV2UR0AAwVI4LXNlYWibTmicTmidTmieaJ91YmgphZQph5SBlGiraK4ph5RiaI5okSmB\nlH2UKGiUTmiVaJZol0sBaJhLAGiZXZRHQADBUjgtc2VhaJtOaJxOaJ1OaJ5on3ViaC2FlCmHlIGU\naLJotSmHlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEc/8MFSOC1zZWFom05onE5onU5o\nnmifdWJoMYWUKYeUgZRouWi8KYeUYmiOjBZxaXNraXQuY2lyY3VpdC5iYXJyaWVylIwHQmFycmll\ncpSTlCmBlH2UKGibTmiVjAdiYXJyaWVylGiXSwVomEsAaJldlGicTmiUTmidTmieaJ91YihoHWgl\naCloLWgxdJQph5SBlGjDaMcph5RiaI6MCWZ1bmN0b29sc5SMB3BhcnRpYWyUk5SMJ3Fpc2tpdC5j\naXJjdWl0LmxpYnJhcnkuc3RhbmRhcmRfZ2F0ZXMueJSMBkNYR2F0ZZSTlIWUUpQoaNApfZROdJRi\nKVKUaCloHYaUKYeUgZRo1WjWKYeUYmiOjChxaXNraXQuY2lyY3VpdC5saWJyYXJ5LnN0YW5kYXJk\nX2dhdGVzLnJ6lIwGUlpHYXRllJOUKYGUfZQoaJROaJWMAnJ6lGiXSwFomEsAaJldlEc/4AAAAAAA\nAGFom05onE5onU5onmifdWJoHYWUKYeUgZRo3WjhKYeUYmiOaNVoKWgdhpQph5SBlGjVaOUph5Ri\naI5o1WgtaB2GlCmHlIGUaNVo6SmHlGJojmjcKYGUfZQoaJROaJVo32iXSwFomEsAaJldlEc/4AAA\nAAAAAGFom05onE5onU5onmifdWJoHYWUKYeUgZRo7WjwKYeUYmiOaNVoLWgdhpQph5SBlGjVaPQp\nh5RiaI5o1WgtaCWGlCmHlIGUaNVo+CmHlGJojmjcKYGUfZQoaJROaJVo32iXSwFomEsAaJldlEc/\n4AAAAAAAAGFom05onE5onU5onmifdWJoJYWUKYeUgZRo/Gj/KYeUYmiOaNVoLWglhpQph5SBlGjV\nagMBAAAph5RiaI5o1WgxaB2GlCmHlIGUaNVqBwEAACmHlGJojmjcKYGUfZQoaJROaJVo32iXSwFo\nmEsAaJldlEc/4AAAAAAAAGFom05onE5onU5onmifdWJoHYWUKYeUgZRqCwEAAGoOAQAAKYeUYmiO\naNVoMWgdhpQph5SBlGjVahIBAAAph5RiaI5o1WgxaCWGlCmHlIGUaNVqFgEAACmHlGJojmjcKYGU\nfZQoaJROaJVo32iXSwFomEsAaJldlEc/4AAAAAAAAGFom05onE5onU5onmifdWJoJYWUKYeUgZRq\nGgEAAGodAQAAKYeUYmiOaNVoMWglhpQph5SBlGjVaiEBAAAph5RiaI5o1WgxaCmGlCmHlIGUaNVq\nJQEAACmHlGJojmjcKYGUfZQoaJROaJVo32iXSwFomEsAaJldlEc/4AAAAAAAAGFom05onE5onU5o\nnmifdWJoKYWUKYeUgZRqKQEAAGosAQAAKYeUYmiOaNVoMWgphpQph5SBlGjVajABAAAph5RiaI5o\nwimBlH2UKGibTmiVaMVol0sFaJhLAGiZXZRonE5olE5onU5onmifdWIoaB1oJWgpaC1oMXSUKYeU\ngZRqNAEAAGo3AQAAKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2URz/wwVI4LXNlYWib\nTmicTmidTmieaJ91YmgdhZQph5SBlGo7AQAAaj4BAAAph5RiaI5o3CmBlH2UKGiUTmiVaN9ol0sB\naJhLAGiZXZRHP+AAAAAAAABhaJtOaJxOaJ1OaJ5on3ViaB2FlCmHlIGUakIBAABqRQEAACmHlGJo\njmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEe/8MFSOC1zZWFom05onE5onU5onmifdWJoHYWU\nKYeUgZRqSQEAAGpMAQAAKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2URz/wwVI4LXNl\nYWibTmicTmidTmieaJ91YmglhZQph5SBlGpQAQAAalMBAAAph5RiaI5o3CmBlH2UKGiUTmiVaN9o\nl0sBaJhLAGiZXZRHP+AAAAAAAABhaJtOaJxOaJ1OaJ5on3ViaCWFlCmHlIGUalcBAABqWgEAACmH\nlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEe/8MFSOC1zZWFom05onE5onU5onmifdWJo\nJYWUKYeUgZRqXgEAAGphAQAAKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UR0AAwVI4\nLXNlYWibTmicTmidTmieaJ91YmgphZQph5SBlGplAQAAamgBAAAph5RiaI5o3CmBlH2UKGiUTmiV\naN9ol0sBaJhLAGiZXZRHP+AAAAAAAABhaJtOaJxOaJ1OaJ5on3ViaCmFlCmHlIGUamwBAABqbwEA\nACmHlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEfAAMFSOC1zZWFom05onE5onU5onmif\ndWJoKYWUKYeUgZRqcwEAAGp2AQAAKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2UR0AA\nwVI4LXNlYWibTmicTmidTmieaJ91YmgthZQph5SBlGp6AQAAan0BAAAph5RiaI5o3CmBlH2UKGiU\nTmiVaN9ol0sBaJhLAGiZXZRHP+AAAAAAAABhaJtOaJxOaJ1OaJ5on3ViaC2FlCmHlIGUaoEBAABq\nhAEAACmHlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEfAAMFSOC1zZWFom05onE5onU5o\nnmifdWJoLYWUKYeUgZRqiAEAAGqLAQAAKYeUYmiOaJEpgZR9lCholE5olWiWaJdLAWiYSwBomV2U\nRz/wwVI4LXNlYWibTmicTmidTmieaJ91YmgxhZQph5SBlGqPAQAAapIBAAAph5RiaI5o3CmBlH2U\nKGiUTmiVaN9ol0sBaJhLAGiZXZRHP+AAAAAAAABhaJtOaJxOaJ1OaJ5on3ViaDGFlCmHlIGUapYB\nAABqmQEAACmHlGJojmiRKYGUfZQoaJROaJVolmiXSwFomEsAaJldlEe/8MFSOC1zZWFom05onE5o\nnU5onmifdWJoMYWUKYeUgZRqnQEAAGqgAQAAKYeUYmiOaMIpgZR9lChom05olWjFaJdLBWiYSwBo\nmV2UaJxOaJROaJ1OaJ5on3ViKGgdaCVoKWgtaDF0lCmHlIGUaqQBAABqpwEAACmHlGJojmjNjBZx\naXNraXQuY2lyY3VpdC5tZWFzdXJllIwHTWVhc3VyZZSTlIWUUpQoaq0BAAApfZROdJRiKVKUaB2F\nlGhRhZSHlIGUarIBAABqswEAAGq0AQAAh5RiaI5qsgEAAGglhZRoTYWUh5SBlGqyAQAAargBAABq\nuQEAAIeUYmiOarIBAABoKYWUaEmFlIeUgZRqsgEAAGq9AQAAar4BAACHlGJojmqyAQAAaC2FlGhF\nhZSHlIGUarIBAABqwgEAAGrDAQAAh5RiaI5qsgEAAGgxhZRoQYWUh5SBlGqyAQAAascBAABqyAEA\nAIeUYmWMCV9hbmNpbGxhc5RdlIwNX2NhbGlicmF0aW9uc5SMC2NvbGxlY3Rpb25zlIwLZGVmYXVs\ndGRpY3SUk5SMCGJ1aWx0aW5zlIwEZGljdJSTlIWUUpSMEF9wYXJhbWV0ZXJfdGFibGWUjB1xaXNr\naXQuY2lyY3VpdC5wYXJhbWV0ZXJ0YWJsZZSMDlBhcmFtZXRlclRhYmxllJOUKYGUTn2UKIwGX3Rh\nYmxllH2UjAVfa2V5c5SPlIwGX25hbWVzlH2UdYaUYowLX3BhcmFtZXRlcnOUTowHX2xheW91dJRO\njA1fZ2xvYmFsX3BoYXNllEcAAAAAAAAAAIwIZHVyYXRpb26UTowEdW5pdJRon4wJX21ldGFkYXRh\nlH2UdWIu\n",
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
