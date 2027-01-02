import unittest

from src.bgmmason_ts.director import parse_director_instruction


def packet():
    return {
        "schema_version": "1.0",
        "request_id": "job-1",
        "instruction_id": "bgm-1",
        "issued_by": "HyperAutomation-TS/Director",
        "approved": True,
        "timeline_duration_ms": 12000,
        "output": {"format": "wav", "sample_rate_hz": 48000},
        "cues": [{
            "cue_id": "pond-tension", "scene_id": "scene-1",
            "start_ms": 0, "duration_ms": 8000, "mood": "quiet tension",
            "style": "cinematic ambient", "approved": True,
            "intensity": 0.45, "instrumentation": ["strings", "low drone"],
            "transition_in": "slow fade", "transition_out": "resolve",
            "loop_intent": False, "theme_id": "main-theme"
        }]
    }


class DirectorBgmIntakeTests(unittest.TestCase):
    def test_accepts_approved_hats_instruction(self):
        job = parse_director_instruction(packet())
        self.assertEqual(job.requests[0].brief.cue_id, "pond-tension")
        self.assertEqual(job.requests[0].brief.instrumentation, ("strings", "low drone"))

    def test_rejects_unapproved_job(self):
        data = packet()
        data["approved"] = False
        with self.assertRaisesRegex(ValueError, "unapproved"):
            parse_director_instruction(data)

    def test_rejects_cue_outside_timeline(self):
        data = packet()
        data["cues"][0]["duration_ms"] = 13000
        with self.assertRaisesRegex(ValueError, "outside"):
            parse_director_instruction(data)

    def test_rejects_duplicate_cue_ids(self):
        data = packet()
        data["cues"].append(dict(data["cues"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_director_instruction(data)


if __name__ == "__main__":
    unittest.main()
