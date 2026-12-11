"""
Rule-Based Expert System for Computer Troubleshooting
Implements a true rule-based expert system with:
- Declarative IF-THEN rules (knowledge base)
- Forward chaining inference engine
- Working memory (facts)
- Rule matching and conflict resolution
"""

from flask import Flask, jsonify, render_template, request

app = Flask(__name__, static_folder='static', template_folder='templates')

PROBLEM_FACTS = {
    '1': {'slow', 'task_manager', 'usage'},
    '2': {'power', 'plugged', 'charging', 'cable'},
    '3': {'wifi', 'internet', 'router'},
    '4': {'freeze', 'usage'},
    '5': {'power_on', 'image', 'monitor', 'cable', 'swap'},
}

# ============================================================================
# KNOWLEDGE BASE - Declarative IF-THEN Rules
# ============================================================================

# Rule structure: {
#     'id': unique identifier,
#     'problem_id': problem category,
#     'conditions': {fact: value},  # IF part
#     'conclusion': str,           # THEN part
#     'recommendation': str,
#     'result': str,
#     'priority': int  # for conflict resolution
# }

KNOWLEDGE_BASE = [
    # Performance Issue Rules
    {
        'id': 'P1',
        'problem_id': '1',
        'conditions': {'slow': 'yes', 'task_manager': 'yes', 'usage': 'yes'},
        'conclusion': 'Running applications are causing the slowdown.',
        'recommendation': 'Close unnecessary applications.',
        'result': 'System performance improves.',
        'priority': 3
    },
    {
        'id': 'P2',
        'problem_id': '1',
        'conditions': {'slow': 'yes', 'task_manager': 'yes', 'usage': 'no'},
        'conclusion': 'The issue is not caused by background processes.',
        'recommendation': 'Check for malware or system file corruption.',
        'result': '',
        'priority': 2
    },
    {
        'id': 'P3',
        'problem_id': '1',
        'conditions': {'slow': 'yes', 'task_manager': 'no'},
        'conclusion': 'Need to check Task Manager first.',
        'recommendation': 'Open Task Manager to check CPU and memory usage.',
        'result': '',
        'priority': 1
    },
    {
        'id': 'P4',
        'problem_id': '1',
        'conditions': {'slow': 'no'},
        'conclusion': 'Performance issue may be intermittent.',
        'recommendation': 'Monitor system performance over time.',
        'result': '',
        'priority': 0
    },

    # Power Issue Rules
    {
        'id': 'PW1',
        'problem_id': '2',
        'conditions': {'power': 'yes', 'plugged': 'yes', 'charging': 'no'},
        'conclusion': 'Battery may be drained or faulty.',
        'recommendation': 'Try replacing the battery or use AC power only.',
        'result': 'System should power on with AC adapter.',
        'priority': 3
    },
    {
        'id': 'PW2',
        'problem_id': '2',
        'conditions': {'power': 'yes', 'plugged': 'yes', 'charging': 'yes', 'cable': 'yes'},
        'conclusion': 'The original power cable is faulty.',
        'recommendation': 'Use the replacement cable.',
        'result': 'System should power on normally.',
        'priority': 4
    },
    {
        'id': 'PW3',
        'problem_id': '2',
        'conditions': {'power': 'yes', 'plugged': 'yes', 'charging': 'yes', 'cable': 'no'},
        'conclusion': 'Power supply or motherboard issue possible.',
        'recommendation': 'Contact IT support for hardware diagnosis.',
        'result': '',
        'priority': 2
    },
    {
        'id': 'PW4',
        'problem_id': '2',
        'conditions': {'power': 'yes', 'plugged': 'no'},
        'conclusion': 'Device not connected to power source.',
        'recommendation': 'Connect the device to a power source.',
        'result': 'System should power on after connection.',
        'priority': 1
    },
    {
        'id': 'PW5',
        'problem_id': '2',
        'conditions': {'power': 'no'},
        'conclusion': 'Power issue may be intermittent.',
        'recommendation': 'Check power button and connections.',
        'result': '',
        'priority': 0
    },

    # Internet Connectivity Rules
    {
        'id': 'I1',
        'problem_id': '3',
        'conditions': {'wifi': 'yes', 'internet': 'no', 'router': 'no'},
        'conclusion': 'Internet problem is external to the computer.',
        'recommendation': 'Check router or internet subscription.',
        'result': 'Contact ISP if router issue persists.',
        'priority': 3
    },
    {
        'id': 'I2',
        'problem_id': '3',
        'conditions': {'wifi': 'yes', 'internet': 'no', 'router': 'yes'},
        'conclusion': 'Computer cannot access internet despite router connection.',
        'recommendation': 'Check DNS settings, firewall, or network adapter drivers.',
        'result': 'System should connect after configuration fix.',
        'priority': 2
    },
    {
        'id': 'I3',
        'problem_id': '3',
        'conditions': {'wifi': 'yes', 'internet': 'yes'},
        'conclusion': 'Internet connection is working.',
        'recommendation': 'No action needed.',
        'result': '',
        'priority': 1
    },
    {
        'id': 'I4',
        'problem_id': '3',
        'conditions': {'wifi': 'no'},
        'conclusion': 'Wi-Fi is not connected.',
        'recommendation': 'Connect to Wi-Fi network or check network adapter.',
        'result': 'System should connect after Wi-Fi setup.',
        'priority': 0
    },

    # Freezing Issue Rules
    {
        'id': 'F1',
        'problem_id': '4',
        'conditions': {'freeze': 'yes', 'usage': 'yes'},
        'conclusion': 'Resource overload due to too many applications.',
        'recommendation': 'Close unnecessary applications and restart the system.',
        'result': 'System should respond normally after cleanup.',
        'priority': 2
    },
    {
        'id': 'F2',
        'problem_id': '4',
        'conditions': {'freeze': 'yes', 'usage': 'no'},
        'conclusion': 'Possible file corruption or malware issue.',
        'recommendation': 'Run antivirus scan and system file checker (sfc /scannow).',
        'result': 'System stability should improve after cleanup.',
        'priority': 1
    },
    {
        'id': 'F3',
        'problem_id': '4',
        'conditions': {'freeze': 'no'},
        'conclusion': 'Freezing may be intermittent.',
        'recommendation': 'Monitor system behavior and check event logs.',
        'result': '',
        'priority': 0
    },

    # Display Issue Rules
    {
        'id': 'D1',
        'problem_id': '5',
        'conditions': {'power_on': 'yes', 'image': 'no', 'monitor': 'no'},
        'conclusion': 'Monitor is turned off.',
        'recommendation': 'Turn on the monitor.',
        'result': 'Display should appear after powering on monitor.',
        'priority': 3
    },
    {
        'id': 'D2',
        'problem_id': '5',
        'conditions': {'power_on': 'yes', 'image': 'no', 'monitor': 'yes', 'cable': 'no'},
        'conclusion': 'Video cable is not connected.',
        'recommendation': 'Connect the video cable properly.',
        'result': 'Display should appear after cable connection.',
        'priority': 2
    },
    {
        'id': 'D3',
        'problem_id': '5',
        'conditions': {'power_on': 'yes', 'image': 'no', 'monitor': 'yes', 'cable': 'yes', 'swap': 'yes'},
        'conclusion': 'The original video cable is faulty.',
        'recommendation': 'Use the replacement cable.',
        'result': 'Display should work with new cable.',
        'priority': 4
    },
    {
        'id': 'D4',
        'problem_id': '5',
        'conditions': {'power_on': 'yes', 'image': 'no', 'monitor': 'yes', 'cable': 'yes', 'swap': 'no'},
        'conclusion': 'Possible GPU or monitor issue.',
        'recommendation': 'Test with another monitor or contact IT support.',
        'result': 'Hardware replacement may be needed.',
        'priority': 1
    },
    {
        'id': 'D5',
        'problem_id': '5',
        'conditions': {'power_on': 'yes', 'image': 'yes'},
        'conclusion': 'Display is working correctly.',
        'recommendation': 'No action needed.',
        'result': '',
        'priority': 0
    },
    {
        'id': 'D6',
        'problem_id': '5',
        'conditions': {'power_on': 'no'},
        'conclusion': 'Computer is not powered on.',
        'recommendation': 'Power on the computer first.',
        'result': 'Display should appear after system boots.',
        'priority': 0
    },
]

# ============================================================================
# INFERENCE ENGINE - Forward Chaining
# ============================================================================

class InferenceEngine:
    """Forward chaining inference engine for rule-based expert system"""

    def __init__(self, knowledge_base):
        self.knowledge_base = knowledge_base

    def match_conditions(self, rule, facts):
        """Check if all conditions of a rule are satisfied by facts"""
        for condition_key, condition_value in rule['conditions'].items():
            if facts.get(condition_key) != condition_value:
                return False
        return True

    def forward_chain(self, problem_id, facts):
        """Apply forward chaining to find matching rules"""
        # Filter rules for the specific problem
        problem_rules = [r for r in self.knowledge_base if r['problem_id'] == problem_id]

        # Find all matching rules
        matching_rules = []
        for rule in problem_rules:
            if self.match_conditions(rule, facts):
                matching_rules.append(rule)

        # Conflict resolution: select rule with highest priority
        if matching_rules:
            # Sort by priority (descending) and return the highest priority rule
            matching_rules.sort(key=lambda x: x['priority'], reverse=True)
            return matching_rules[0]

        return None

    def diagnose(self, problem_id, answers):
        """Main diagnosis method using forward chaining"""
        # Apply forward chaining
        matched_rule = self.forward_chain(problem_id, answers)

        if matched_rule:
            return {
                'conclusion': matched_rule['conclusion'],
                'recommendation': matched_rule['recommendation'],
                'result': matched_rule['result'],
                'rule_id': matched_rule['id']  # For debugging/tracing
            }
        else:
            return {
                'conclusion': 'Insufficient information to make a diagnosis.',
                'recommendation': 'Please answer more questions.',
                'result': '',
                'rule_id': None
            }

# Initialize inference engine
inference_engine = InferenceEngine(KNOWLEDGE_BASE)

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/diagnose', methods=['POST'])
def diagnose():
    """Handle expert system diagnosis requests using rule-based inference"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'Request body must be a JSON object.'}), 400

    problem_id = data.get('problemId')
    if not isinstance(problem_id, str) or problem_id not in PROBLEM_FACTS:
        return jsonify({'error': 'Choose a supported problem category.'}), 400

    answers = data.get('answers')
    if not isinstance(answers, dict):
        return jsonify({'error': 'Answers must be provided as an object.'}), 400
    if any(key not in PROBLEM_FACTS[problem_id] for key in answers):
        return jsonify({'error': 'Answers include a question not used by this category.'}), 400
    if any(not isinstance(value, str) or value not in {'yes', 'no'} for value in answers.values()):
        return jsonify({'error': 'Each answer must be either "yes" or "no".'}), 400

    result = inference_engine.diagnose(problem_id, answers)
    result.pop('rule_id', None)
    return jsonify(result)

@app.route('/api/rules', methods=['GET'])
def get_rules():
    """API endpoint to view all rules (for debugging/educational purposes)"""
    problem_id = request.args.get('problem_id')
    if problem_id:
        filtered_rules = [r for r in KNOWLEDGE_BASE if r['problem_id'] == problem_id]
        return jsonify({'rules': filtered_rules})
    return jsonify({'rules': KNOWLEDGE_BASE})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Rule-Based Expert System - Computer Troubleshooting")
    print("="*60)
    print("\nKnowledge Base: {} rules loaded".format(len(KNOWLEDGE_BASE)))
    print("Inference Engine: Forward Chaining")
    print("\nServer starting...")
    print("\n📍 Local server running at:")
    print("   " + "http://127.0.0.1:5000")
    print("\n   Open this address in your browser")
    print("   Press Ctrl+C to stop the server")
    print("\n" + "="*60 + "\n")

    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)
