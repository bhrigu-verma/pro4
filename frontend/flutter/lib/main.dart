import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

void main() => runApp(const SehatSaathiApp());

class SehatSaathiApp extends StatelessWidget {
  const SehatSaathiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SehatSaathi AI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF0066FF),
          brightness: Brightness.light,
        ),
        useMaterial3: true,
        fontFamily: 'Inter',
        appBarTheme: const AppBarTheme(
          centerTitle: true,
          elevation: 0,
        ),
      ),
      home: const HomePage(),
    );
  }
}

// ===== HOME PAGE WITH BOTTOM NAVIGATION =====
class HomePage extends StatefulWidget {
  const HomePage({super.key});
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int _currentIndex = 0;
  final List<Widget> _pages = [
    const DashboardPage(),
    const ConsultationPage(),
    const HealthToolsPage(),
    const ProfilePage(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _pages[_currentIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: (i) => setState(() => _currentIndex = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home), label: 'Home'),
          NavigationDestination(icon: Icon(Icons.chat_outlined), selectedIcon: Icon(Icons.chat), label: 'Consult'),
          NavigationDestination(icon: Icon(Icons.health_and_safety_outlined), selectedIcon: Icon(Icons.health_and_safety), label: 'Tools'),
          NavigationDestination(icon: Icon(Icons.person_outline), selectedIcon: Icon(Icons.person), label: 'Profile'),
        ],
      ),
    );
  }
}

// ===== DASHBOARD PAGE =====
class DashboardPage extends StatelessWidget {
  const DashboardPage({super.key});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Greeting
              Row(
                children: [
                  CircleAvatar(
                    radius: 24,
                    backgroundColor: theme.colorScheme.primaryContainer,
                    child: const Text('👋', style: TextStyle(fontSize: 22)),
                  ),
                  const SizedBox(width: 14),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('नमस्ते!', style: theme.textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
                      Text('How are you feeling today?', style: theme.textTheme.bodyMedium?.copyWith(color: Colors.grey[600])),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: 24),

              // Quick Actions
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(colors: [Color(0xFF0066FF), Color(0xFF00C896)]),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('🩺 AI Health Consultation', style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 6),
                    Text('Describe symptoms in Hindi or English', style: TextStyle(color: Colors.white.withValues(alpha: 0.85), fontSize: 13)),
                    const SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton(
                        onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const HomePage())),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.white,
                          foregroundColor: const Color(0xFF0066FF),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        ),
                        child: const Text('Start Free Consultation', style: TextStyle(fontWeight: FontWeight.w700)),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Feature Grid
              Text('Quick Actions', style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              const SizedBox(height: 14),
              GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: 12,
                crossAxisSpacing: 12,
                childAspectRatio: 1.3,
                children: [
                  _featureCard('🔬', 'Lab Report', 'Parse & interpret', const Color(0xFFF0E6FF), () {}),
                  _featureCard('💊', 'Medications', 'Track & interactions', const Color(0xFFE6FFF5), () {}),
                  _featureCard('🧠', 'Mental Health', 'PHQ-9 & GAD-7', const Color(0xFFFFF3E6), () {}),
                  _featureCard('💪', 'Health Score', 'Risk assessment', const Color(0xFFE6F0FF), () {}),
                  _featureCard('🤰', 'Pregnancy', 'Week-by-week tracking', const Color(0xFFFFE6E9), () {}),
                  _featureCard('🍎', 'Nutrition', 'Indian diet plans', const Color(0xFFE6FFF5), () {}),
                  _featureCard('📊', 'Chronic Care', 'Diabetes & BP', const Color(0xFFF0E6FF), () {}),
                  _featureCard('🏥', 'Find Hospital', 'Nearby facilities', const Color(0xFFFFF3E6), () {}),
                ],
              ),
              const SizedBox(height: 24),

              // Health Tips
              Text('Health Tips', style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              const SizedBox(height: 14),
              _tipCard('💧 Stay hydrated', 'Drink 8-10 glasses of water daily, especially in summer.', Colors.blue),
              const SizedBox(height: 10),
              _tipCard('🚶 Walk daily', '30 minutes of brisk walking reduces heart disease risk by 30%.', Colors.green),
              const SizedBox(height: 10),
              _tipCard('🥗 Eat local', 'Seasonal fruits and millets are nutritious and affordable.', Colors.orange),
            ],
          ),
        ),
      ),
    );
  }

  Widget _featureCard(String emoji, String title, String subtitle, Color bgColor, VoidCallback onTap) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: bgColor,
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(emoji, style: const TextStyle(fontSize: 28)),
            const SizedBox(height: 8),
            Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
            Text(subtitle, style: TextStyle(fontSize: 11, color: Colors.grey[700])),
          ],
        ),
      ),
    );
  }

  Widget _tipCard(String title, String desc, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: Colors.grey.shade200),
      ),
      child: Row(
        children: [
          Container(
            width: 4, height: 44,
            decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(2)),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                const SizedBox(height: 2),
                Text(desc, style: TextStyle(fontSize: 12, color: Colors.grey[600])),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// ===== CONSULTATION CHAT PAGE =====
class ConsultationPage extends StatefulWidget {
  const ConsultationPage({super.key});
  @override
  State<ConsultationPage> createState() => _ConsultationPageState();
}

class _ConsultationPageState extends State<ConsultationPage> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<Map<String, String>> _messages = [];
  String? _sessionId;
  String? _patientId;
  bool _loading = false;
  final String _apiBase = 'http://10.0.2.2:8000/api/v1';

  @override
  void initState() {
    super.initState();
    _messages.add({'role': 'system', 'text': '🏥 Welcome to SehatSaathi AI.\nTell me your symptoms in Hindi or English.\n\nस्वागत है। अपने लक्षण बताएं।'});
  }

  Future<void> _initSession() async {
    final pRes = await http.post(
      Uri.parse('$_apiBase/patients'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'full_name': 'App User', 'consent_data_processing': true}),
    ).timeout(const Duration(seconds: 10));
    if (pRes.statusCode != 200) throw Exception('Patient creation failed');
    _patientId = jsonDecode(pRes.body)['id'];

    final sRes = await http.post(
      Uri.parse('$_apiBase/sessions'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'patient_id': _patientId, 'channel': 'app', 'language': 'hi', 'chief_complaint': ''}),
    ).timeout(const Duration(seconds: 10));
    if (sRes.statusCode != 200) throw Exception('Session creation failed');
    _sessionId = jsonDecode(sRes.body)['id'];
  }

  void _scrollToBottom() {
    Future.delayed(const Duration(milliseconds: 100), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  Future<void> _sendMessage([String? quickText]) async {
    final text = (quickText ?? _controller.text).trim();
    if (text.isEmpty || _loading) return;

    setState(() {
      _messages.add({'role': 'user', 'text': text});
      _loading = true;
      _controller.clear();
    });
    _scrollToBottom();

    try {
      if (_sessionId == null) await _initSession();
      final res = await http.post(
        Uri.parse('$_apiBase/sessions/$_sessionId/message'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'text': text}),
      ).timeout(const Duration(seconds: 15));

      if (res.statusCode != 200) throw Exception(jsonDecode(res.body)['detail'] ?? 'Error');
      final data = jsonDecode(res.body);
      String reply = data['reply'] ?? '';
      if (data['emergency_advice'] != null) reply += '\n\n⚠️ ${data['emergency_advice']}';

      setState(() {
        _messages.add({'role': 'assistant', 'text': reply});
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _messages.add({'role': 'error', 'text': '❌ Error: $e'});
        _loading = false;
      });
    }
    _scrollToBottom();
  }

  @override
  void dispose() {
    _controller.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('🩺 ', style: TextStyle(fontSize: 20)),
            Text('AI Consultation', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 17)),
          ],
        ),
        backgroundColor: const Color(0xFF0066FF),
        foregroundColor: Colors.white,
      ),
      body: Column(
        children: [
          // Chat Messages
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.all(16),
              itemCount: _messages.length + (_loading ? 1 : 0),
              itemBuilder: (ctx, i) {
                if (i == _messages.length && _loading) {
                  return _typingIndicator();
                }
                final msg = _messages[i];
                return _chatBubble(msg['role']!, msg['text']!);
              },
            ),
          ),
          // Quick Actions
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            child: Row(
              children: [
                _quickAction('🤒 बुखार', 'मुझे बुखार है'),
                _quickAction('🤕 सिरदर्द', 'सिरदर्द हो रहा है'),
                _quickAction('🤢 पेट दर्द', 'पेट में दर्द है'),
                _quickAction('🤧 खांसी', 'खांसी और सर्दी'),
                _quickAction('💔 Chest', 'I have chest pain'),
              ],
            ),
          ),
          // Input
          Container(
            padding: const EdgeInsets.fromLTRB(12, 8, 8, 12),
            decoration: BoxDecoration(
              color: Colors.grey[50],
              border: Border(top: BorderSide(color: Colors.grey.shade200)),
            ),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _controller,
                    maxLength: 2000,
                    maxLines: 3,
                    minLines: 1,
                    decoration: InputDecoration(
                      hintText: 'अपने लक्षण लिखें...',
                      border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide(color: Colors.grey.shade300)),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                      counterText: '',
                      filled: true,
                      fillColor: Colors.white,
                    ),
                    onSubmitted: (_) => _sendMessage(),
                  ),
                ),
                const SizedBox(width: 8),
                FloatingActionButton.small(
                  onPressed: _loading ? null : () => _sendMessage(),
                  backgroundColor: const Color(0xFF0066FF),
                  child: const Icon(Icons.send, size: 18, color: Colors.white),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _chatBubble(String role, String text) {
    final isUser = role == 'user';
    final isSystem = role == 'system';
    final isError = role == 'error';

    return Align(
      alignment: isUser ? Alignment.centerRight : (isSystem ? Alignment.center : Alignment.centerLeft),
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.8),
        decoration: BoxDecoration(
          color: isUser
              ? const Color(0xFF0066FF)
              : isError
                  ? const Color(0xFFFFEBEE)
                  : isSystem
                      ? const Color(0xFFFFF8E1)
                      : const Color(0xFFF2F4F7),
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(16),
            topRight: const Radius.circular(16),
            bottomLeft: Radius.circular(isUser ? 16 : 4),
            bottomRight: Radius.circular(isUser ? 4 : 16),
          ),
        ),
        child: Text(
          text,
          style: TextStyle(
            color: isUser ? Colors.white : (isError ? Colors.red[800] : Colors.black87),
            fontSize: 14,
            height: 1.5,
          ),
        ),
      ),
    );
  }

  Widget _typingIndicator() {
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: const Color(0xFFF2F4F7),
          borderRadius: BorderRadius.circular(16),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: List.generate(3, (i) => TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: 1),
            duration: Duration(milliseconds: 600 + i * 200),
            builder: (_, v, __) => Container(
              margin: const EdgeInsets.symmetric(horizontal: 3),
              width: 8, height: 8,
              decoration: BoxDecoration(
                color: Colors.grey.withValues(alpha: 0.3 + v * 0.4),
                shape: BoxShape.circle,
              ),
            ),
          )),
        ),
      ),
    );
  }

  Widget _quickAction(String label, String text) {
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: ActionChip(
        label: Text(label, style: const TextStyle(fontSize: 12)),
        onPressed: () => _sendMessage(text),
        backgroundColor: const Color(0xFFE6F0FF),
        side: BorderSide.none,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
    );
  }
}

// ===== HEALTH TOOLS PAGE =====
class HealthToolsPage extends StatelessWidget {
  const HealthToolsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('🏥 Health Tools', style: TextStyle(fontWeight: FontWeight.w700)),
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          _toolSection('Screening & Assessment', [
            _toolTile(context, '🧠', 'Mental Health', 'PHQ-9 & GAD-7 screening', Colors.purple),
            _toolTile(context, '💪', 'Health Score', 'Calculate risk score', Colors.blue),
            _toolTile(context, '⚖️', 'BMI Calculator', 'Check your BMI', Colors.teal),
          ]),
          const SizedBox(height: 20),
          _toolSection('Chronic Care', [
            _toolTile(context, '🩸', 'Diabetes Tracker', 'Log sugar readings', Colors.red),
            _toolTile(context, '❤️', 'BP Monitor', 'Track blood pressure', Colors.pink),
            _toolTile(context, '💊', 'Medication Tracker', 'Reminders & interactions', Colors.green),
          ]),
          const SizedBox(height: 20),
          _toolSection('Family Health', [
            _toolTile(context, '🤰', 'Pregnancy Tracker', 'Week-by-week guide', Colors.orange),
            _toolTile(context, '👶', 'Vaccination Schedule', 'NIS immunization', Colors.indigo),
            _toolTile(context, '📏', 'Growth Check', 'WHO growth standards', Colors.cyan),
          ]),
          const SizedBox(height: 20),
          _toolSection('Wellness', [
            _toolTile(context, '🍎', 'Diet Planner', 'Indian nutrition plans', Colors.green),
            _toolTile(context, '🏥', 'Find Hospital', 'Nearby facilities', Colors.blue),
            _toolTile(context, '🔬', 'Lab Reports', 'Parse & interpret', Colors.purple),
          ]),
          const SizedBox(height: 24),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: const Color(0xFFFFF8E1),
              borderRadius: BorderRadius.circular(14),
            ),
            child: const Text(
              '⚕️ ये उपकरण सलाहकार हैं। गंभीर स्थिति में डॉक्टर से मिलें।\nThese tools are assistive. Consult a doctor for serious conditions.',
              style: TextStyle(fontSize: 12, color: Color(0xFFE65100)),
              textAlign: TextAlign.center,
            ),
          ),
        ],
      ),
    );
  }

  Widget _toolSection(String title, List<Widget> children) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
        const SizedBox(height: 10),
        ...children,
      ],
    );
  }

  Widget _toolTile(BuildContext context, String emoji, String title, String subtitle, Color color) {
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        leading: Container(
          width: 44, height: 44,
          decoration: BoxDecoration(
            color: color.withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Center(child: Text(emoji, style: const TextStyle(fontSize: 22))),
        ),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
        subtitle: Text(subtitle, style: const TextStyle(fontSize: 12)),
        trailing: const Icon(Icons.chevron_right),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        tileColor: Colors.white,
        onTap: () {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('$title — Coming soon!'), duration: const Duration(seconds: 1)),
          );
        },
      ),
    );
  }
}

// ===== PROFILE PAGE =====
class ProfilePage extends StatelessWidget {
  const ProfilePage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Profile', style: TextStyle(fontWeight: FontWeight.w700))),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          // User Card
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              gradient: const LinearGradient(colors: [Color(0xFF0066FF), Color(0xFF00C896)]),
              borderRadius: BorderRadius.circular(20),
            ),
            child: const Row(
              children: [
                CircleAvatar(radius: 30, backgroundColor: Colors.white24, child: Icon(Icons.person, size: 32, color: Colors.white)),
                SizedBox(width: 16),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('App User', style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.w700)),
                    Text('SehatSaathi Member', style: TextStyle(color: Colors.white70, fontSize: 13)),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(height: 20),
          _profileTile(Icons.language, 'Language / भाषा', 'Hindi'),
          _profileTile(Icons.local_hospital, 'ABHA ID', 'Not linked'),
          _profileTile(Icons.history, 'Consultation History', 'View all'),
          _profileTile(Icons.description, 'My Documents', 'Lab reports, prescriptions'),
          _profileTile(Icons.privacy_tip, 'Privacy & Data', 'DPDP compliant'),
          _profileTile(Icons.info_outline, 'About SehatSaathi', 'v2.0 • ABDM Compliant'),
          const SizedBox(height: 24),
          const Text(
            '⚕️ यह सलाहकार उपकरण है, अंतिम निदान नहीं।\nNot a substitute for professional medical advice.',
            style: TextStyle(color: Colors.grey, fontSize: 11),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  static Widget _profileTile(IconData icon, String title, String subtitle) {
    return Container(
      margin: const EdgeInsets.only(bottom: 6),
      child: ListTile(
        leading: Icon(icon, color: const Color(0xFF0066FF)),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
        subtitle: Text(subtitle, style: const TextStyle(fontSize: 12)),
        trailing: const Icon(Icons.chevron_right, size: 18),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        tileColor: Colors.white,
      ),
    );
  }
}
