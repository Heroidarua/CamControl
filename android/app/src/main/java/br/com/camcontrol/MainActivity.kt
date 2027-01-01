package br.com.camcontrol

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { CamControlHome() }
    }
}

@Composable
fun CamControlHome() {
    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(
                modifier = Modifier.fillMaxSize().padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp),
                horizontalAlignment = Alignment.Start
            ) {
                Text("CamControl", style = MaterialTheme.typography.headlineLarge)
                Text("Central de câmeras IP", style = MaterialTheme.typography.titleMedium)
                Card {
                    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Seu ambiente está pronto para começar.")
                        Text("Próxima etapa: conectar à API e listar as câmeras cadastradas.")
                    }
                }
                Text("Versão 0.1.0", style = MaterialTheme.typography.labelMedium)
            }
        }
    }
}
