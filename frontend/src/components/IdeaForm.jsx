import React, { useState } from 'react';
import { Send } from 'lucide-react';

export default function IdeaForm({ onSubmitIdea, isLoading }) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    target_audience: '',
    industry: '',
    geographic_scope: 'Global',
  });

  const [errors, setErrors] = useState({});

  const validate = () => {
    const newErrors = {};
    if (!formData.title.trim()) {
      newErrors.title = 'Startup Idea Title is required.';
    } else if (formData.title.trim().length < 2) {
      newErrors.title = 'Title must be at least 2 characters long.';
    }

    if (!formData.description.trim()) {
      newErrors.description = 'Startup Idea Description is required.';
    } else if (formData.description.trim().length < 15) {
      newErrors.description = 'Please provide at least 15 characters describing your idea.';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: null }));
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!validate()) {
      document.getElementById(formData.title.trim().length < 2 ? 'title' : 'description')?.focus();
      return;
    }

    const payload = {
      title: formData.title.trim(),
      description: formData.description.trim(),
      target_audience: formData.target_audience.trim() || null,
      industry: formData.industry.trim() || null,
      geographic_scope: formData.geographic_scope.trim() || 'Global',
    };

    onSubmitIdea(payload);
  };

  const fillSampleData = () => {
    setFormData({
      title: 'FarmConnect',
      description:
        'An AI-powered platform connecting local farmers directly with urban consumers and restaurants, eliminating middlemen while predicting crop demand and charging a small commission per order.',
      target_audience: 'Small-scale farmers and urban consumers',
      industry: 'Agriculture',
      geographic_scope: 'India',
    });
    setErrors({});
  };

  const fields = [
    ['title','Working title','Give your idea a name',120],
    ['description','Idea description','Describe the problem, your solution, and who would use it.',4000],
    ['target_audience','Target audience','e.g. Independent retailers',300],
    ['industry','Industry','e.g. Retail technology',150],
    ['geographic_scope','Geographic scope','e.g. Global',150]
  ];
  return <form className="panel idea-form" onSubmit={handleSubmit} noValidate>
    <header><h2>Venture brief</h2><button type="button" disabled={isLoading} onClick={fillSampleData}>Use sample pitch</button></header>
    <details className="guide"><summary>What makes a useful pitch?</summary><dl>{Object.entries({"Problem":"What problem are you solving?","Solution":"How does your product solve it?","Audience":"Who will use or buy it?","Market":"What demand have you observed?","Innovation":"How does your approach differ?","Business model":"How will the venture earn revenue?"}).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl></details><div className="fields">{fields.map(([name,label,placeholder,max],i)=>{
      const Tag=name==='description'?'textarea':'input';
      return <label key={name} className={i<2?'wide':''}>{label} <small>{i<2?'Required':'Optional'}</small>
        <Tag name={name} id={name} required={i<2} disabled={isLoading} maxLength={max} placeholder={placeholder} value={formData[name]} onChange={handleChange} aria-invalid={!!errors[name]} aria-describedby={errors[name]?name+'-error':undefined}/>
        {name==='description' && <small>{formData[name].length} / 4,000</small>}
        {errors[name] && <span className="error" role="alert" id={name+'-error'}>{errors[name]}</span>}</label>;
    })}</div><button className="primary" disabled={isLoading}>{isLoading?'Analyzing idea…':'Run validation'} <Send size={16}/></button></form>;
}
