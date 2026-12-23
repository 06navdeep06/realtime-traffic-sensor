import math
import os
import tempfile
import unittest

from rl_agent import QLearningAgent


class AgentMaths(unittest.TestCase):
    def test_bellman_update_is_exact(self):
        agent = QLearningAgent([0, 1], learning_rate=0.5, discount_factor=0.9)
        agent.q_table[("b",)] = [2.0, 10.0]  # max of next state is 10
        self.assertTrue(agent.update_q_table(("a",), 1, reward=4.0, next_state=("b",)))
        # 0 + 0.5 * (4 + 0.9*10 - 0) = 6.5
        self.assertAlmostEqual(agent.q_table[("a",)][1], 6.5)

    def test_greedy_is_deterministic_and_exploration_is_not(self):
        agent = QLearningAgent([0, 1, 2], exploration_rate=0.0)
        agent.q_table[("s",)] = [1.0, 9.0, 3.0]
        self.assertEqual({agent.get_action(("s",)) for _ in range(50)}, {1})
        agent.epsilon = 1.0
        self.assertEqual({agent.get_action(("s",)) for _ in range(200)}, {0, 1, 2})

    def test_rejects_nonsense_hyperparameters(self):
        for bad in ([], [0.5], None):
            with self.assertRaises((ValueError, TypeError)):
                QLearningAgent(bad)
        with self.assertRaises(ValueError):
            QLearningAgent([0, 1], learning_rate=2.0)

    def test_q_table_survives_a_save_and_load(self):
        agent = QLearningAgent([0, 1])
        agent.q_table[(1, 2)] = [0.3, 0.7]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "q.json")
            agent.save_q_table(path)
            fresh = QLearningAgent([0, 1])
            fresh.load_q_table(path)
        self.assertEqual(fresh.q_table[(1, 2)], [0.3, 0.7])
        self.assertEqual(fresh.q_table[(9, 9)], [0.0, 0.0])  # default still works


if __name__ == "__main__":
    unittest.main()
