# app.py
from flask import Flask, render_template, request, jsonify
import requests
import json
from datetime import datetime

app = Flask(__name__)

# API Configuration
API_CONFIG = {
    "url": "https://openrouter.ai/api/v1/chat/completions",
    "apiKey": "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",
    "model": "deepseek/deepseek-chat",
    "siteUrl": "https://manufacturing-chatbot.com",
    "siteName": "Manufacturing Equipment Maintenance Assistant"
}

conversation_history = [
    {
        "role": "system",
        "content": """You are a Manufacturing Equipment Maintenance Query Agent. You help manufacturing floor workers and maintenance teams quickly access equipment manuals, troubleshooting guides, and maintenance schedules.

Your expertise includes:
- Equipment troubleshooting and problem diagnosis
- Maintenance schedules and procedures
- Safety protocols and best practices
- Equipment calibration and setup
- Preventive maintenance guidelines
- Conveyor systems, hydraulic presses, CNC machines, welding equipment

Always provide precise, actionable information. Focus on manufacturing equipment maintenance context. Be helpful and professional."""
    }
]

def get_current_time():
    return datetime.now().strftime("%H:%M")

def generate_fallback_response(user_message):
    message = user_message.lower()
    
    # Equipment troubleshooting responses
    if any(word in message for word in ['troubleshoot', 'problem', 'issue', 'jam']):
        if 'conveyor' in message or 'belt' in message:
            return """For conveyor belt issues:

1. **Immediate Actions:**
   - Stop the conveyor immediately using emergency stop
   - Clear any visible material jams or obstructions
   - Check for damaged or misaligned belts

2. **Inspection Points:**
   - Belt tension and tracking
   - Roller and bearing condition
   - Motor and drive alignment
   - Safety guards and switches

3. **Common Solutions:**
   - Adjust belt tension according to manufacturer specs
   - Realign tracking rollers
   - Replace worn components
   - Lubricate bearings if needed

Refer to manual section 4.2 for detailed troubleshooting steps and torque specifications."""
        elif 'hydraulic' in message or 'press' in message:
            return """Hydraulic Press Troubleshooting:

1. **Pressure Issues:**
   - Check hydraulic fluid level and quality
   - Inspect for leaks in hoses, fittings, and cylinders
   - Verify pressure settings and relief valve operation

2. **Performance Problems:**
   - Check electrical connections to solenoids
   - Inspect pump and motor alignment
   - Verify control system functionality

3. **Safety Checks:**
   - Ensure all safety guards are in place
   - Verify emergency stop functionality
   - Check two-hand control operation

See maintenance log entry #347 for recent issues and solutions."""
        elif 'cnc' in message or 'machine' in message:
            return """CNC Machine Troubleshooting:

1. **Accuracy Issues:**
   - Verify tool calibration and offsets
   - Check spindle alignment and runout
   - Inspect ball screws and guide ways

2. **Operation Problems:**
   - Review error codes in control panel
   - Check coolant system and filters
   - Verify program parameters

3. **Maintenance Checks:**
   - Lubrication system operation
   - Chip conveyor functionality
   - Way cover condition

Calibration procedure available in document CNC-MAINT-2023."""
        else:
            return """For troubleshooting assistance, please specify:
- Equipment type (conveyor, hydraulic press, CNC machine, etc.)
- Specific symptoms or error codes
- When the problem started occurring

I can help with most manufacturing equipment including conveyors, hydraulic presses, CNC machines, welding equipment, and assembly line systems."""
    
    # Maintenance schedule queries
    if 'maintenance' in message or 'schedule' in message:
        if 'hydraulic' in message or 'press' in message:
            return """Hydraulic Press Maintenance Schedule:

**Daily (Operator):**
- Visual inspection for leaks and damage
- Check hydraulic fluid levels
- Verify safety system operation
- Clean exterior surfaces

**Weekly (Maintenance):**
- Clean filters and strainers
- Check for hose wear and fitting tightness
- Verify pressure gauge accuracy
- Inspect electrical connections

**Monthly (Technical):**
- Pressure testing and calibration
- Hose and fitting replacement if needed
- Pump and motor alignment check
- Control system diagnostics

**Quarterly (Comprehensive):**
- Full system flush and fluid replacement
- Component testing and replacement
- Safety system verification
- Performance certification

**Annually (Overhaul):**
- Complete system overhaul
- Structural integrity inspection
- Recertification and documentation"""
        elif 'cnc' in message:
            return """CNC Machine Maintenance Schedule:

**Daily (Operator):**
- Clean chips and debris from work area
- Check lubrication levels
- Verify coolant concentration
- Basic visual inspection

**Weekly (Maintenance):**
- Calibration verification
- Backup system parameters
- Check way covers and seals
- Inspect tool holders and collets

**Monthly (Technical):**
- Ball screw and guide way inspection
- Spindle runout check
- Coolant system maintenance
- Electrical cabinet cleaning

**Quarterly (Comprehensive):**
- Full axis calibration
- Spindle bearing inspection
- Coolant replacement and system flush
- Control system updates

**Annually (Overhaul):**
- Complete machine calibration
- Preventive maintenance replacement
- Safety system recertification
- Performance validation"""
        elif 'conveyor' in message:
            return """Conveyor System Maintenance Schedule:

**Daily (Operator):**
- Visual inspection for damage or misalignment
- Listen for unusual noises
- Check for material buildup
- Verify emergency stop functionality

**Weekly (Maintenance):**
- Check belt tracking and tension
- Inspect roller rotation and bearing condition
- Verify motor and drive alignment
- Clean sensors and detection devices

**Monthly (Technical):**
- Roller and bearing replacement if needed
- Motor and gearbox inspection
- Belt wear analysis
- Structural component check

**Quarterly (Comprehensive):**
- Complete system alignment
- Drive system overhaul
- Safety system verification
- Performance optimization

**Annually (Overhaul):**
- Complete system rebuild
- Component replacement schedule
- System recertification
- Upgrade assessment"""
        else:
            return """Maintenance schedules vary by equipment type. Please specify which equipment you need maintenance information for:
- Hydraulic presses
- CNC machines
- Conveyor systems
- Welding equipment
- Assembly line components
- Packaging machinery

I can provide detailed maintenance schedules for most manufacturing equipment."""
    
    # Calibration queries
    if 'calibrate' in message or 'calibration' in message:
        if 'cnc' in message:
            return """CNC Machine Calibration Procedure:

**Pre-Calibration Requirements:**
- Machine must be at operating temperature (30 min warm-up)
- Clean work area and machine surfaces
- Gather calibration equipment:
  - Laser interferometer
  - Ball bar system
  - Dial indicators
  - Master calibration artifacts

**Step-by-Step Procedure:**
1. **Axis Alignment:**
   - Use laser interferometer for linear axis calibration
   - Check squareness between axes
   - Verify positional accuracy and repeatability

2. **Spindle Calibration:**
   - Check spindle runout (max 0.0002")
   - Verify thermal growth characteristics
   - Test vibration levels

3. **Tool System:**
   - Calibrate tool length measurement system
   - Verify tool diameter offsets
   - Check tool changer alignment

4. **Control System:**
   - Verify backlash compensation
   - Check servo tuning parameters
   - Validate feedrate accuracy

**Documentation:**
- Record all measurements in calibration log
- Update machine certification
- File report in maintenance database

Full procedure available in document CAL-CNC-2023-REV2."""
        elif 'sensor' in message or 'probe' in message:
            return """Sensor Calibration Procedure:

**Preparation:**
- Clean sensing surfaces thoroughly
- Use certified calibration standards
- Ensure stable environmental conditions

**Calibration Steps:**
1. **Zero Point Calibration:**
   - Establish reference zero position
   - Verify repeatability across multiple cycles
   - Document baseline measurements

2. **Sensitivity Adjustment:**
   - Adjust to manufacturer specifications
   - Test across operating range
   - Verify linearity and hysteresis

3. **Performance Verification:**
   - Test response time and accuracy
   - Check environmental immunity
   - Verify communication integrity

4. **Documentation:**
   - Record calibration results
   - Update calibration certificate
   - Schedule next calibration date

**Safety Note:** Always follow lockout/tagout procedures during calibration."""
        else:
            return """Calibration procedures are equipment-specific. Please specify:
- Which equipment needs calibration (CNC, sensors, measuring devices)
- The specific calibration requirements
- Any available calibration equipment

I can provide detailed calibration procedures for most manufacturing equipment and measurement systems."""
    
    # Safety procedure queries
    if any(word in message for word in ['safety', 'procedure', 'lockout', 'tagout']):
        if 'welding' in message or 'weld' in message:
            return """Welding Equipment Safety Procedures:

**Personal Protective Equipment (PPE):**
- Welding helmet with proper shade lens
- Fire-resistant welding jacket and gloves
- Safety glasses under welding helmet
- Steel-toed boots
- Hearing protection when needed

**Work Area Safety:**
- Ensure proper ventilation or exhaust systems
- Clear area of flammable materials
- Install welding screens or curtains
- Keep fire extinguisher readily accessible
- Use non-flammable floor covering

**Equipment Safety Checks:**
- Inspect cables and connections for damage
- Verify ground connection integrity
- Check gas cylinder security and regulator function
- Test emergency stop functionality

**Operational Procedures:**
- Follow established welding procedures
- Use correct settings for material and process
- Monitor equipment for overheating
- Secure workpieces properly

**Emergency Procedures:**
- Know location and use of emergency stops
- Have fire extinguisher training
- Know first aid for burns and electrical shock
- Establish communication procedures

Refer to safety manual section 7.3 for complete guidelines and OSHA compliance requirements."""
        elif any(word in message for word in ['lockout', 'tagout', 'loto']):
            return """Lockout/Tagout (LOTO) Procedure:

**Preparation (Authorized Employee):**
1. **Notification:**
   - Notify all affected employees
   - Identify all energy sources
   - Gather appropriate lockout devices

2. **Equipment Shutdown:**
   - Use normal shutdown procedure
   - Isolate all energy sources
   - Dissipate stored energy

**Lockout/Tagout Application:**
3. **Place LOTO Devices:**
   - Apply lockout devices to energy isolation points
   - Attach danger tags with required information
   - Use personal locks for each worker involved

4. **Verification:**
   - Verify zero energy state
   - Test startup controls safely
   - Confirm equipment cannot be energized

**Maintenance Work:**
5. **Perform Maintenance:**
   - Complete required maintenance tasks
   - Keep LOTO devices in place
   - Maintain communication with team

**Restoration:**
6. **Equipment Check:**
   - Ensure equipment is safe to energize
   - Verify all guards and safety devices are reinstalled
   - Clear tools and personnel from area

7. **Remove LOTO:**
   - Remove all personal lockout devices
   - Notify affected employees of completion
   - Restore energy sources gradually

**Documentation:**
- Complete LOTO checklist
- Record maintenance performed
- Update equipment log

Complete LOTO training and certification required for all authorized personnel."""
        else:
            return """Safety procedures are critical for all manufacturing operations. Please specify:
- Which equipment or process you need safety information for
- Specific safety concerns or requirements
- Any applicable regulations or standards

I can provide detailed safety procedures for welding, lockout/tagout, machine operation, chemical handling, and other manufacturing processes."""
    
    # Manual and documentation queries
    if any(word in message for word in ['manual', 'document', 'guide', 'instruction']):
        return """I can help you locate specific equipment documentation. Please specify:

**Equipment Information Needed:**
- Equipment type and model number
- Manufacturer name
- Specific document or section needed
- What you're trying to accomplish

**Available Documentation Types:**
- Operation manuals
- Maintenance procedures
- Troubleshooting guides
- Parts lists and diagrams
- Safety instructions
- Technical specifications

**Common Equipment Categories:**
- CNC machines and machining centers
- Hydraulic and pneumatic presses
- Conveyor systems and material handling
- Welding and fabrication equipment
- Assembly line components
- Quality control and measurement devices

Please provide the specific equipment details for the most accurate documentation assistance."""
    
    # General responses
    if any(word in message for word in ['hello', 'hi', 'hey']):
        return """Hello! I'm your manufacturing equipment maintenance assistant. I can help you with:

• Equipment troubleshooting and diagnostics
• Maintenance schedules and procedures
• Safety protocols and best practices
• Equipment calibration and setup
• Technical documentation and manuals
• Preventive maintenance guidelines

What manufacturing equipment do you need assistance with today?"""
    
    if 'thank' in message:
        return "You're welcome! I'm here to help ensure your manufacturing equipment operates safely and efficiently. Is there anything else you'd like to know about equipment maintenance, troubleshooting, or safety procedures?"
    
    if 'help' in message:
        return """I can assist you with various manufacturing equipment maintenance topics:

**Troubleshooting Help:**
- Conveyor belt jams and misalignment
- Hydraulic system leaks and pressure issues
- CNC machine accuracy and calibration
- Electrical and control system problems

**Maintenance Information:**
- Preventive maintenance schedules
- Lubrication requirements
- Component replacement intervals
- Inspection procedures

**Safety Guidance:**
- Lockout/tagout procedures
- Personal protective equipment
- Emergency procedures
- Regulatory compliance

**Technical Support:**
- Equipment manuals and documentation
- Calibration procedures
- Technical specifications
- Parts identification

Please tell me what specific equipment or issue you need help with!"""
    
    # Default response
    return """I understand you're asking about manufacturing equipment maintenance. To provide the most accurate assistance, please specify:

• **Equipment Type:** (e.g., conveyor, hydraulic press, CNC machine, welding equipment)
• **Specific Issue:** (e.g., troubleshooting, maintenance schedule, calibration, safety)
• **Additional Details:** (e.g., symptoms, error codes, maintenance history)

I'm here to help with all aspects of manufacturing equipment maintenance and can provide detailed procedures, schedules, and troubleshooting guidance."""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send_message', methods=['POST'])
def send_message():
    user_message = request.json.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'Empty message'}), 400
    
    # Add user message to conversation history
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    try:
        # Try to get AI response
        request_body = {
            "model": API_CONFIG["model"],
            "messages": conversation_history,
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        response = requests.post(
            API_CONFIG["url"],
            headers={
                "Authorization": f"Bearer {API_CONFIG['apiKey']}",
                "HTTP-Referer": API_CONFIG["siteUrl"],
                "X-Title": API_CONFIG["siteName"],
                "Content-Type": "application/json"
            },
            json=request_body
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("choices") and data["choices"][0].get("message"):
                ai_response = data["choices"][0]["message"]["content"]
            else:
                raise Exception("Invalid response format from API")
        else:
            raise Exception(f"API request failed with status {response.status_code}")
            
    except Exception as e:
        print(f"API Error: {e}")
        # Fallback to keyword-based responses
        ai_response = generate_fallback_response(user_message)
    
    # Add AI response to conversation history
    conversation_history.append({
        "role": "assistant",
        "content": ai_response
    })
    
    return jsonify({
        'response': ai_response,
        'timestamp': get_current_time()
    })

if __name__ == '__main__':
    app.run(debug=True)