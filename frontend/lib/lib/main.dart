import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'features/auth/auth_provider.dart';
import 'screens/home_screen.dart';
import 'screens/login_screen.dart';

void main() {
  runApp(const SisComApp());
}

class SisComApp extends StatelessWidget {
  const SisComApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => AuthProvider(),
      child: MaterialApp(
        title: 'SisCom',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF2F6F4E)),
          useMaterial3: true,
        ),
        home: const _PortaoDeAcesso(),
      ),
    );
  }
}

/// Decide, com base no AuthProvider, se mostra o login, a home ou um
/// spinner enquanto verifica se já existe um token salvo.
class _PortaoDeAcesso extends StatelessWidget {
  const _PortaoDeAcesso();

  @override
  Widget build(BuildContext context) {
    final status = context.watch<AuthProvider>().status;
    switch (status) {
      case StatusAuth.carregando:
        return const Scaffold(body: Center(child: CircularProgressIndicator()));
      case StatusAuth.logado:
        return const HomeScreen();
      case StatusAuth.deslogado:
        return const LoginScreen();
    }
  }
}
