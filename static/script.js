/**
 * RuleBot Legacy & Direct Entry Point Script
 * Integrates modular components for direct script loading.
 */

// If modular scripts are not loaded via HTML tags, ensure standard event listeners work
if (typeof window.RuleBotChat === 'undefined') {
    console.log('RuleBot legacy script loading...');
}
