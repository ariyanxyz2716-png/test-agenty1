package com.smartdental.agent

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import java.net.HttpURLConnection
import java.net.URL

private fun fetch(base: String, key: String): List<String> {
    val c = URL(base.trim().trimEnd('/') + "/leads").openConnection() as HttpURLConnection
    try {
        c.connectTimeout = 10000
        c.readTimeout = 10000
        c.setRequestProperty("x-api-key", key)
        check(c.responseCode == 200) { "Server returned ${c.responseCode}" }
        val a = JSONArray(c.inputStream.bufferedReader().use { it.readText() })
        return List(a.length()) {
            val o = a.getJSONObject(it)
            "${o.getString("name")} (${o.getString("city")})\nScore ${o.getInt("score")}: ${o.getString("category")}"
        }
    } finally {
        c.disconnect()
    }
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { Leads() } } }
    }
}

@Composable
private fun Leads() {
    var url by remember { mutableStateOf("") }
    var key by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("Enter server URL and API key") }
    var leads by remember { mutableStateOf(emptyList<String>()) }
    var busy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Column(Modifier.safeDrawingPadding().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        OutlinedTextField(url, { url = it }, Modifier.fillMaxWidth(), label = { Text("Server URL") })
        OutlinedTextField(key, { key = it }, Modifier.fillMaxWidth(), label = { Text("API key") },
            visualTransformation = PasswordVisualTransformation())
        Button(enabled = !busy, onClick = {
            busy = true
            status = "Loading..."
            scope.launch {
                runCatching { withContext(Dispatchers.IO) { fetch(url, key) } }
                    .onSuccess { leads = it; status = "${it.size} leads" }
                    .onFailure { status = "Error: ${it.message}" }
                busy = false
            }
        }) { Text("Load leads") }
        Text(status)
        LazyColumn { items(leads) { Text(it, Modifier.padding(vertical = 8.dp)) } }
    }
}
