"""Text shown on every department page.

All departments use the same template (department_detail.html) and the same
sections; only the wording below differs.  Missing keys fall back to defaults
built from the department name, so a new department works without any text.
"""

CONTENT = {
    'CSE': {
        'tagline': 'Computing, software, and intelligent systems for a digital world.',
        'overview': [
            'Computer Science and Engineering (CSE) is a dynamic branch that deals with computers, programming, software, and computational systems. It combines mathematics, electronics, and logic to design efficient systems and real-world solutions.',
            'Students learn programming languages, data structures, algorithms, operating systems, computer networks, and artificial intelligence - building both theory and practical skills.',
        ],
        'cards': [
            ('Software', 'Development, web, cloud, and application engineering.'),
            ('Data & AI', 'Data science, machine learning, and intelligent systems.'),
            ('Security', 'Networks, cybersecurity, and reliable computing.'),
        ],
        'vision': 'To create globally competent computer science graduates with strong ethics and innovation skills.',
        'mission': [
            'Provide quality education in computing theory and practice.',
            'Encourage research, entrepreneurship, and lifelong learning.',
            'Develop industry-ready professionals through labs and projects.',
        ],
        'facilities': [
            'Programming and Software Development Labs',
            'Networking and Systems Lab',
            'Project and Innovation Lab',
            'High-speed campus network and computing resources',
        ],
        'placement': 'CSE students are guided for careers in software development, data science, cybersecurity, cloud, and product engineering through training and placement support.',
        'hod_text': 'Welcome to the Department of Computer Science and Engineering. It is an honour to welcome young minds to this institute. CSE deals with the design and construction of computing systems that society needs to function efficiently.',
    },
    'EEE': {
        'tagline': 'Power, electronics, and control systems for a sustainable future.',
        'overview': [
            'Electrical and Electronics Engineering (EEE) blends electrical power engineering with modern electronics, control systems, and embedded technology. Students learn circuit theory, electrical machines, power systems, power electronics, and renewable energy applications.',
            'The department prepares graduates for careers in utilities, industrial automation, electronics manufacturing, and research through lab practice, projects, and industry exposure.',
        ],
        'cards': [
            ('Core focus', 'Power systems, machines, electronics, and control.'),
            ('Labs', 'Electrical machines, circuits, and power electronics labs.'),
            ('Careers', 'Utilities, automation, R&D, and electronics industries.'),
        ],
        'vision': 'To be a centre of excellence in electrical and electronics education, producing industry-ready engineers with strong ethics.',
        'mission': [
            'Deliver quality teaching with modern laboratories and practical learning.',
            'Encourage innovation in power, electronics, and sustainable energy.',
            'Build professional skills through projects, seminars, and industry collaboration.',
        ],
        'facilities': [
            'Electrical Machines Laboratory',
            'Circuits and Measurements Lab',
            'Power Electronics Lab',
            'Control Systems and Simulation facilities',
        ],
        'placement': 'EEE students are prepared for roles in power utilities, manufacturing, automation, and electronics through training, projects, and placement support.',
        'hod_text': 'Welcome to Electrical and Electronics Engineering. Our faculty and labs support strong fundamentals and applied learning so students can grow into confident professionals.',
    },
    'ME': {
        'tagline': 'Design, manufacturing, and thermal systems that power industry and innovation.',
        'overview': [
            'Mechanical Engineering covers design, production, thermal engineering, and industrial systems. Students gain strong fundamentals in mechanics, manufacturing processes, CAD/CAM, and energy systems.',
        ],
        'cards': [
            ('Design', 'Machine design, CAD modelling, and product development.'),
            ('Manufacturing', 'Workshop practice, production technology, and quality.'),
            ('Thermal', 'Heat transfer, thermodynamics, and fluid machinery.'),
        ],
        'vision': 'Develop skilled mechanical engineers with creativity, safety awareness, and industrial readiness.',
        'mission': [
            'Strengthen theory with workshop and laboratory practice.',
            'Promote design thinking and sustainable engineering solutions.',
            'Connect students with industry through projects and training.',
        ],
        'facilities': [
            'Workshop and Manufacturing Lab',
            'Thermal and Fluid Mechanics Lab',
            'CAD / CAM facility',
            'Material testing and metrology support',
        ],
        'placement': 'Graduates pursue careers in manufacturing, automotive, energy, and design consultancy with placement guidance and skill training.',
        'hod_text': 'Mechanical Engineering at GEC Kaadoor focuses on practical competence and professional growth. We welcome students who want to build, invent, and improve systems that serve society.',
    },
    'AUT': {
        'tagline': 'Vehicle design, powertrains, and mobility technology.',
        'overview': [
            'Automobile Engineering deals with the design, development, manufacture, and maintenance of vehicles. Students study engine technology, vehicle dynamics, transmission, chassis design, and modern electric and hybrid mobility.',
        ],
        'cards': [
            ('Powertrain', 'Engines, transmissions, and electric drive systems.'),
            ('Vehicle design', 'Chassis, body, suspension, and vehicle dynamics.'),
            ('Mobility', 'Electric vehicles, safety, and emission control.'),
        ],
        'facilities': ['Automobile Engineering Workshop', 'Engine Testing Laboratory', 'Vehicle Dynamics and Design Lab', 'CAD / CAE facility'],
        'placement': 'Graduates can work in automotive manufacturing, vehicle design, service and testing, and electric mobility companies.',
    },
    'CE': {
        'tagline': 'Infrastructure, structures, and sustainable construction.',
        'overview': [
            'The Civil Engineering department focuses on the design, construction, and maintenance of infrastructure such as buildings, roads, bridges, dams, and water systems.',
            'Key areas of study: Structural Engineering, Geotechnical Engineering, Transportation Engineering, Environmental Engineering, Water Resources Engineering, and Construction Management.',
        ],
        'cards': [
            ('Labs', 'Surveying, material testing, concrete, and geotechnical labs.'),
            ('Software', 'AutoCAD, STAAD.Pro, Revit, and project tools.'),
            ('Practice', 'Field study, consultancy exposure, and industry talks.'),
        ],
        'vision': 'To excel in civil engineering education and contribute to sustainable infrastructure development.',
        'mission': [
            'Impart strong fundamentals with laboratory and field exposure.',
            'Promote sustainable and ethical engineering practice.',
            'Support industry and community through consultancy and projects.',
        ],
        'facilities': [
            'Surveying Laboratory',
            'Material Testing and Concrete Lab',
            'Geotechnical Laboratory',
            'CAD and structural analysis software facilities',
        ],
        'placement': 'Civil graduates find opportunities in construction, infrastructure, government projects, consulting, and project management.',
        'hod_text': 'Welcome to Civil Engineering at GEC Kaadoor. Our department develops engineers who can design, build, and maintain the infrastructure society depends on, with a focus on quality, safety, and sustainability.',
    },
    'BT': {
        'tagline': 'Biology and engineering working together for health, food, and the environment.',
        'overview': [
            'Biotechnology Engineering applies engineering principles to living systems. Students study biochemistry, microbiology, genetic engineering, bioprocess engineering, and bioinformatics.',
        ],
        'cards': [
            ('Bioprocess', 'Fermentation, bioreactors, and downstream processing.'),
            ('Genetics', 'Molecular biology and genetic engineering.'),
            ('Bioinformatics', 'Computational tools for biological data.'),
        ],
        'facilities': ['Microbiology Laboratory', 'Biochemistry and Molecular Biology Lab', 'Bioprocess Engineering Lab', 'Bioinformatics computing facility'],
        'placement': 'Graduates work in pharmaceuticals, food processing, healthcare, agriculture, environmental management, and research.',
    },
    'FE': {
        'tagline': 'Investigating failures, evidence, and safety in engineering systems.',
        'overview': [
            'Forensic Engineering investigates failures of structures, machines, materials, and systems to establish their causes. Students learn failure analysis, evidence handling, material testing, safety standards, and technical reporting.',
        ],
        'cards': [
            ('Failure analysis', 'Finding the root cause of structural and mechanical failures.'),
            ('Evidence', 'Collection, testing, and documentation of evidence.'),
            ('Safety', 'Codes, standards, and risk assessment.'),
        ],
        'facilities': ['Materials and Failure Analysis Laboratory', 'Non-destructive Testing facility', 'Digital Forensics and Imaging Lab', 'Simulation and reporting tools'],
        'placement': 'Graduates can work in forensic labs, insurance and safety consultancy, quality assurance, and investigation agencies.',
    },
    'AIDS': {
        'tagline': 'Data, algorithms, and intelligent systems.',
        'overview': [
            'Artificial Intelligence and Data Science combines machine learning, statistics, data engineering, and computing. Students learn to collect, analyse, and learn from data to build intelligent applications.',
        ],
        'cards': [
            ('Machine learning', 'Supervised, unsupervised, and deep learning.'),
            ('Data engineering', 'Databases, big data, and analytics pipelines.'),
            ('Applied AI', 'Vision, language, and decision-support systems.'),
        ],
        'facilities': ['AI and Machine Learning Lab', 'Data Analytics Lab', 'High-performance computing resources', 'Project and Innovation Lab'],
        'placement': 'Graduates pursue careers as data scientists, ML engineers, analysts, and AI application developers.',
    },
    'IOT': {
        'tagline': 'Connected devices, sensors, and smart systems.',
        'overview': [
            'Internet of Things (IoT) engineering connects sensors, embedded devices, networks, and cloud platforms. Students learn embedded programming, wireless communication, cloud services, and data-driven automation.',
        ],
        'cards': [
            ('Embedded', 'Microcontrollers, sensors, and actuators.'),
            ('Networking', 'Wireless protocols and edge-to-cloud communication.'),
            ('Smart systems', 'Smart home, industry, and agriculture solutions.'),
        ],
        'facilities': ['IoT and Embedded Systems Lab', 'Wireless Sensor Networks Lab', 'Cloud and Edge Computing facility', 'Prototyping and Innovation Lab'],
        'placement': 'Graduates work in embedded product design, smart-device companies, automation, and cloud services.',
    },
    'CYS': {
        'tagline': 'Protecting data, networks, and digital systems.',
        'overview': [
            'Cybersecurity engineering focuses on protecting computer systems, networks, and data from attacks. Students learn cryptography, network security, ethical hacking, digital forensics, and secure software development.',
        ],
        'cards': [
            ('Network security', 'Firewalls, intrusion detection, and secure networks.'),
            ('Cryptography', 'Encryption, authentication, and secure protocols.'),
            ('Forensics', 'Incident response and digital investigation.'),
        ],
        'facilities': ['Cybersecurity and Ethical Hacking Lab', 'Network Security Lab', 'Digital Forensics Lab', 'Secure computing infrastructure'],
        'placement': 'Graduates work as security analysts, penetration testers, SOC engineers, and security consultants.',
    },
    'EIE': {
        'tagline': 'Measurement, sensors, and industrial control.',
        'overview': [
            'Electronics and Instrumentation Engineering deals with sensors, measurement systems, and the automatic control of industrial processes. Students study transducers, process control, PLC/SCADA, and biomedical instrumentation.',
        ],
        'cards': [
            ('Sensors', 'Transducers and signal conditioning.'),
            ('Control', 'Process control, PLC, and SCADA systems.'),
            ('Instrumentation', 'Industrial and biomedical instruments.'),
        ],
        'facilities': ['Instrumentation and Measurement Lab', 'Process Control Lab', 'PLC and SCADA facility', 'Electronics and Simulation Lab'],
        'placement': 'Graduates work in process industries, automation companies, instrument manufacturing, and power plants.',
    },
    'AVS': {
        'tagline': 'Avionics, navigation, and space electronics.',
        'overview': [
            'Avionics and Space Electronics covers the electronic systems used in aircraft and spacecraft: navigation, communication, flight control, radar, and satellite systems.',
        ],
        'cards': [
            ('Avionics', 'Flight control, navigation, and cockpit systems.'),
            ('Space systems', 'Satellite communication and payload electronics.'),
            ('Radar', 'Radar, sensing, and signal processing.'),
        ],
        'facilities': ['Avionics Systems Lab', 'Communication and Radar Lab', 'Embedded and Control Systems Lab', 'Simulation and design tools'],
        'placement': 'Graduates can work with aerospace organisations, defence electronics, satellite and communication companies.',
    },
    'ELC': {
        'tagline': 'Where electrical engineering meets computing.',
        'overview': [
            'Electrical and Computer Engineering integrates electrical systems with computing. Students study digital systems, embedded computing, control, power electronics, and software for intelligent devices.',
        ],
        'cards': [
            ('Digital systems', 'Computer architecture and embedded design.'),
            ('Electrical', 'Circuits, power, and control.'),
            ('Software', 'Programming for hardware and automation.'),
        ],
        'facilities': ['Digital Systems and Computer Architecture Lab', 'Embedded Systems Lab', 'Electrical Circuits and Machines Lab', 'Project and Innovation Lab'],
        'placement': 'Graduates work in hardware and embedded design, automation, electronics, and software companies.',
    },
    'ENE': {
        'tagline': 'Clean energy and a sustainable environment.',
        'overview': [
            'Energy and Environment Engineering deals with renewable energy, energy efficiency, pollution control, and sustainable development. Students learn solar and wind systems, energy auditing, waste management, and environmental impact assessment.',
        ],
        'cards': [
            ('Renewable energy', 'Solar, wind, and bio-energy systems.'),
            ('Efficiency', 'Energy auditing and conservation.'),
            ('Environment', 'Pollution control and sustainability.'),
        ],
        'facilities': ['Renewable Energy Laboratory', 'Environmental Engineering Lab', 'Energy Audit and Management facility', 'Simulation and modelling tools'],
        'placement': 'Graduates work in renewable energy firms, environmental consultancy, utilities, and sustainability roles.',
    },
    'EC': {
        'tagline': 'Electronics, communication, and embedded technology.',
        'overview': [
            'Electronics and Communication Engineering forms the backbone of modern connectivity and intelligent systems. The curriculum covers analog and digital electronics, microprocessors, communication systems, embedded systems, and signal processing.',
            'With advanced laboratories and simulation tools, students gain hands-on experience that complements theoretical learning and prepares them for industry and research.',
        ],
        'cards': [
            ('Electronics', 'Analog, digital, and microprocessor systems.'),
            ('Communication', 'Signal processing and modern communication links.'),
            ('Embedded', 'Microcontrollers, IoT, and intelligent devices.'),
        ],
        'vision': 'To be a leading centre for electronics and communication education with innovation and industry relevance.',
        'mission': [
            'Offer strong foundational and advanced ECE learning.',
            'Promote hands-on lab work, embedded systems, and communication projects.',
            'Develop ethical, skilled professionals for the electronics industry.',
        ],
        'facilities': [
            'Analog and Digital Electronics Labs',
            'Communication Systems Lab',
            'Microprocessor / Embedded Systems Lab',
            'Simulation and project workspaces',
        ],
        'hod_text': 'Welcome to ECE. Our department nurtures students in electronics, communication, and embedded technologies with a balance of theory, labs, and real-world problem solving.',
    },
    'AS': {
        'tagline': 'Supporting all branches with core science education.',
        'overview': [
            'The Applied Science department strengthens first-year and foundation learning through mathematics, engineering physics, chemistry, and communication skills. It builds analytical thinking for all engineering programmes at GEC Kaadoor.',
        ],
        'cards': [
            ('Mathematics', 'Engineering mathematics and problem-solving skills.'),
            ('Physics & Chemistry', 'Lab-based science for engineering applications.'),
            ('Communication', 'Language and soft skills for professional growth.'),
        ],
        'vision': 'Provide a rigorous scientific foundation that enables excellence across engineering disciplines.',
        'mission': [
            'Deliver concept-driven teaching with laboratory practice.',
            'Encourage curiosity, experimentation, and academic integrity.',
            'Support interdisciplinary learning for all departments.',
        ],
        'facilities': ['Physics Laboratory', 'Chemistry Laboratory', 'Language and communication support'],
        'placement': 'Applied Science prepares students for all engineering branches; placement support is provided through the respective departments.',
        'hod_text': 'Applied Science is the gateway to engineering learning. We help students build confidence in fundamentals and develop habits of clear thinking.',
    },
}


def content_for(dept):
    """Return the page text for a registry entry, filling gaps with defaults."""
    name = dept['name']
    data = CONTENT.get(dept['code'], {})
    return {
        'tagline': data.get('tagline') or f'Department of {name}, GEC Kaadoor.',
        'overview': data.get('overview') or [
            f'The Department of {name} at GEC Kaadoor offers programmes under the University of Information Technology and Communication of Kerala (UITCK) curriculum.'
        ],
        'cards': data.get('cards') or [],
        'vision': data.get('vision') or f'To be a centre of excellence in {name} education, producing skilled and ethical engineers.',
        'mission': data.get('mission') or [
            'Deliver quality teaching supported by laboratories and projects.',
            'Encourage innovation, research, and lifelong learning.',
            'Develop industry-ready professionals with strong ethics.',
        ],
        'facilities': data.get('facilities') or ['Department laboratories', 'Project and innovation workspace', 'Campus computing and library resources'],
        'placement': data.get('placement') or f'{name} graduates are supported with training, internships, and placement guidance.',
        'hod_text': data.get('hod_text') or f'Welcome to the Department of {name} at GEC Kaadoor. We focus on strong fundamentals, practical skills, and professional growth.',
    }
